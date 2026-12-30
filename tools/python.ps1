# Runs a script with Python 3: with the launcher that its installer brings, or else with what is called python here.
# Not with python3: Windows has a program of that name that only opens the Microsoft Store.
function Invoke-Python {
    if (Get-Command py -CommandType Application -ErrorAction SilentlyContinue) { & py -3 @args }
    elseif (Get-Command python -CommandType Application -ErrorAction SilentlyContinue) { & python @args }
    else { throw 'Python 3 is missing. It fetches the map of Paris: install it from https://www.python.org/downloads/' }
}
