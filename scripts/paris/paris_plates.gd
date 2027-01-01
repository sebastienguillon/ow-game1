class_name ParisPlates
extends RefCounted
## Dynamic LRU street-name plate atlas for Paris.
##
## Replaces keeping the full 16384 x 12144 names.png (~126.5 MB VRAM) permanently resident with a
## compact 4096 x 2112 R8 RenderingDevice atlas (16 x 16 = 256 active slots, 3 exact mip levels,
## ~11.3 MB VRAM) backed by a seekable per-plate compressed cache in user:// (~4.5 MB on disk).
## paris.gdshader reads textureSize(names, 0) / vec2(256.0, 132.0), so zero shader changes are needed.

## The plates of the second picture follow those of the first one (names_picture in street_things.py): one alone has room for 7,936.
const SOURCES: Array[String] = ["res://assets/paris/names.png", "res://assets/paris/names_2.png"]
const CACHE_PATH := "user://paris_plates_v1.bin"
const MAGIC := "PPL1"
const PLATE_W := 256
const PLATE_H := 132
const PLATE_BYTES := PLATE_W * PLATE_H
const COLS := 16
const ROWS := 16
const SLOTS := COLS * ROWS
const MIPS := 3          ## 256x132, 128x66, 64x33 — exact integer divisors, zero inter-tile mip bleed.

static var _rd: RenderingDevice
static var _atlas_rd := RID()
static var _staging_rds: Array[RID] = []
static var _wrapper: Texture2DRD
static var _file: FileAccess
static var _offsets := PackedInt32Array()
static var _blob_start := 0
static var _count := 0
static var _ready := false
static var _plate_to_slot := {}            ## raw plate id -> atlas slot (0..SLOTS-1)
static var _slot_plate := PackedInt32Array()
static var _slot_refs := PackedInt32Array()
static var _slot_stamp := PackedInt32Array()
static var _clock := 0


## Prepares the LRU tables and, when a GPU renderer is active, the RD atlas and seekable plate cache.
static func prepare() -> void:
	if _ready:
		return
	_ready = true
	_reset_tables()
	if DisplayServer.get_name() == "headless":
		return
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	if not _open_cache():
		_build_cache()
		_open_cache()
	_make_atlas()
	ParisLook.set_names_texture(_wrapper)


## Returns the GPU Texture2DRD atlas (or null in headless mode).
static func texture() -> Texture2D:
	prepare()
	return _wrapper


## Maps a raw street-plate id into a ref-counted atlas slot (0..SLOTS-1), uploading on cache miss.
static func acquire(plate_id: int) -> int:
	if not _ready:
		prepare()
	_clock += 1
	if _plate_to_slot.has(plate_id):
		var slot: int = _plate_to_slot[plate_id]
		_slot_refs[slot] += 1
		_slot_stamp[slot] = _clock
		return slot
	var best := -1
	var best_stamp := 1 << 60
	for s in SLOTS:
		if _slot_refs[s] == 0:
			if _slot_plate[s] < 0:
				best = s
				break
			if _slot_stamp[s] < best_stamp:
				best_stamp = _slot_stamp[s]
				best = s
	if best < 0:
		# All 256 slots are simultaneously ref-counted (unreachable in Paris); fall back safely.
		return 0
	var prev := _slot_plate[best]
	if prev >= 0:
		_plate_to_slot.erase(prev)
	_slot_plate[best] = plate_id
	_slot_refs[best] = 1
	_slot_stamp[best] = _clock
	_plate_to_slot[plate_id] = best
	if _rd != null and _atlas_rd.is_valid():
		_upload_plate(best, plate_id)
	return best


## Decrements the active ref-count on `plate_id`; keeps it warm in the LRU slot until evicted.
static func release(plate_id: int) -> void:
	if not _ready or not _plate_to_slot.has(plate_id):
		return
	var slot: int = _plate_to_slot[plate_id]
	_slot_refs[slot] = maxi(_slot_refs[slot] - 1, 0)


## Number of currently cached slots (for diagnostics and budget tests).
static func cached_count() -> int:
	return _plate_to_slot.size()


## Number of slots with active references (for diagnostics and budget tests).
static func active_count() -> int:
	var n := 0
	for r in _slot_refs:
		if r > 0:
			n += 1
	return n


## Releases GPU textures and closes the cache file. Safe to call repeatedly.
static func close() -> void:
	ParisLook.set_names_texture(null)
	_wrapper = null
	if _rd != null:
		if _atlas_rd.is_valid():
			_rd.free_rid(_atlas_rd)
			_atlas_rd = RID()
		for r in _staging_rds:
			if r.is_valid():
				_rd.free_rid(r)
		_staging_rds.clear()
		_rd = null
	if _file != null:
		_file.close()
		_file = null
	_offsets = PackedInt32Array()
	_blob_start = 0
	_count = 0
	_reset_tables()
	_ready = false


static func _reset_tables() -> void:
	_plate_to_slot.clear()
	_slot_plate.resize(SLOTS)
	_slot_plate.fill(-1)
	_slot_refs.resize(SLOTS)
	_slot_refs.fill(0)
	_slot_stamp.resize(SLOTS)
	_slot_stamp.fill(0)
	_clock = 0


static func _source_sig() -> Array:
	var mtime := 0
	var sz := 0
	for source in SOURCES:
		mtime += FileAccess.get_modified_time(source)
		var f := FileAccess.open(source, FileAccess.READ)
		if f != null:
			sz += f.get_length()
	return [mtime, sz]


static func _open_cache() -> bool:
	if not FileAccess.file_exists(CACHE_PATH):
		return false
	var f := FileAccess.open(CACHE_PATH, FileAccess.READ)
	if f == null or f.get_length() < 32:
		return false
	if f.get_buffer(4).get_string_from_ascii() != MAGIC:
		return false
	var sig := _source_sig()
	var mtime := f.get_64()
	var sz := f.get_64()
	if mtime != int(sig[0]) or sz != int(sig[1]):
		return false
	var count := f.get_32()
	var pw := f.get_32()
	var ph := f.get_32()
	if pw != PLATE_W or ph != PLATE_H or count <= 0:
		return false
	var off_bytes := f.get_buffer((count + 1) * 4)
	if off_bytes.size() != (count + 1) * 4:
		return false
	_offsets = off_bytes.to_int32_array()
	_blob_start = f.get_position()
	_count = count
	_file = f
	return true


## One-time cold build: decodes the 6 MB lossless names.png directly (never loading the 126.5 MB .ctex),
## slices and ZSTD-compresses each 256 x 132 plate in parallel, and writes the seekable cache file.
static func _build_cache() -> void:
	var blobs: Array = []
	for source in SOURCES:
		blobs.append_array(_plates_of(source))
	var count := blobs.size()
	if count == 0:
		return
	var offsets := PackedInt32Array()
	offsets.resize(count + 1)
	var pos := 0
	for i in count:
		offsets[i] = pos
		pos += (blobs[i] as PackedByteArray).size()
	offsets[count] = pos
	var sig := _source_sig()
	var f := FileAccess.open(CACHE_PATH, FileAccess.WRITE)
	if f == null:
		return
	f.store_buffer(MAGIC.to_ascii_buffer())
	f.store_64(int(sig[0]))
	f.store_64(int(sig[1]))
	f.store_32(count)
	f.store_32(PLATE_W)
	f.store_32(PLATE_H)
	f.store_buffer(offsets.to_byte_array())
	for i in count:
		f.store_buffer(blobs[i] as PackedByteArray)
	f.close()


## The plates of one picture, each of them packed.
static func _plates_of(source: String) -> Array:
	var img: Image
	var png_bytes := FileAccess.get_file_as_bytes(source)
	if not png_bytes.is_empty():
		img = Image.new()
		if img.load_png_from_buffer(png_bytes) != OK:
			img = null
	if img == null:
		var tex := ResourceLoader.load(source, "", ResourceLoader.CACHE_MODE_IGNORE) as Texture2D
		if tex == null:
			return []
		img = tex.get_image()
		if img == null:
			return []
		if img.is_compressed():
			img.decompress()
	if img.get_format() != Image.FORMAT_L8 and img.get_format() != Image.FORMAT_R8:
		img.convert(Image.FORMAT_R8)
	var src_w := img.get_width()
	var src_h := img.get_height()
	var src_cols := src_w / PLATE_W
	var src_rows := src_h / PLATE_H
	var count := src_cols * src_rows
	if count <= 0:
		return []
	var blobs: Array = []
	blobs.resize(count)
	var job := WorkerThreadPool.add_group_task(func(i: int) -> void:
		var cx := (i % src_cols) * PLATE_W
		var cy := (i / src_cols) * PLATE_H
		var buf := img.get_region(Rect2i(cx, cy, PLATE_W, PLATE_H)).get_data()
		blobs[i] = buf.compress(FileAccess.COMPRESSION_ZSTD)
	, count, -1, true, "Paris plate cache")
	WorkerThreadPool.wait_for_group_task_completion(job)
	return blobs


static func _make_atlas() -> void:
	var fmt := RDTextureFormat.new()
	fmt.texture_type = RenderingDevice.TEXTURE_TYPE_2D
	fmt.format = RenderingDevice.DATA_FORMAT_R8_UNORM
	fmt.width = COLS * PLATE_W
	fmt.height = ROWS * PLATE_H
	fmt.mipmaps = MIPS
	fmt.usage_bits = RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_TO_BIT
	_atlas_rd = _rd.texture_create(fmt, RDTextureView.new())
	_rd.texture_clear(_atlas_rd, Color(0, 0, 0, 0), 0, MIPS, 0, 1)
	_staging_rds.clear()
	for mip in MIPS:
		var sf := RDTextureFormat.new()
		sf.texture_type = RenderingDevice.TEXTURE_TYPE_2D
		sf.format = RenderingDevice.DATA_FORMAT_R8_UNORM
		sf.width = PLATE_W >> mip
		sf.height = PLATE_H >> mip
		sf.usage_bits = RenderingDevice.TEXTURE_USAGE_CAN_UPDATE_BIT | RenderingDevice.TEXTURE_USAGE_CAN_COPY_FROM_BIT
		_staging_rds.append(_rd.texture_create(sf, RDTextureView.new()))
	_wrapper = Texture2DRD.new()
	_wrapper.texture_rd_rid = _atlas_rd


static func _upload_plate(slot: int, plate_id: int) -> void:
	var raw := PackedByteArray()
	if _file != null and plate_id >= 0 and plate_id < _count:
		var start := _offsets[plate_id]
		var length := _offsets[plate_id + 1] - start
		if length > 0:
			_file.seek(_blob_start + start)
			raw = _file.get_buffer(length).decompress(PLATE_BYTES, FileAccess.COMPRESSION_ZSTD)
	if raw.size() != PLATE_BYTES:
		raw = PackedByteArray()
		raw.resize(PLATE_BYTES)
	var col := slot % COLS
	var row := slot / COLS
	var img := Image.create_from_data(PLATE_W, PLATE_H, false, Image.FORMAT_R8, raw)
	for mip in MIPS:
		var w := PLATE_W >> mip
		var h := PLATE_H >> mip
		var bytes := raw if mip == 0 else img.get_data()
		_rd.texture_update(_staging_rds[mip], 0, bytes)
		_rd.texture_copy(_staging_rds[mip], _atlas_rd, Vector3.ZERO, Vector3(col * w, row * h, 0), Vector3(w, h, 1), 0, mip, 0, 0)
		if mip + 1 < MIPS:
			img.shrink_x2()
