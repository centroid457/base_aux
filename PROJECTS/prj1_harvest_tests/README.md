# USAGE 

1. settings_default.py - change it
2. start execution test

on PYCHARM
1. open test__harvest.py
2. press Ctrl+Shift+F10

on OS TERMINAL
1. start cmd terminal on project directory
2. call "pytest"

# PREINSTALL=PRE_SKIP
first time on IOT you need to call test with PRE_SKIP=FALSE!!!
so all dependencies should once installed on IOT.


# FILES/MODULES
## 0=ENVIRONMENT
PyCharm - the best way! best informative! for partial explore and debugging
os terminal - could use just for one start and waiting final results

## 1=USER PLACES
settings_default.py - select exact address and transport
-reports/ - all saved html reports for any test started
test__harvest.py - all testes, 

## 2=HARVEST PLACES
utils.py - main objects for harvest - device
conftest.py - main objects for tests - functions/fixtures
scripts/ - scripts/files with could send to IOT device on tests

## 3=UNIVERSAL PLACES
base_aux/ - aux module

## 4=OTHER
all other files is not necessary! not used!
just an exploration and attempts
