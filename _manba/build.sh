set -e
PY=$HOME/anaconda3/bin/python3
(cd build && node build1.mjs ../raw 1 >/dev/null); $PY t/lung.py; $PY t/heart.py | awk '{print $NF}' | paste -sd+ - | bc; $PY t/bake.py | grep normal; $PY t/fib.py; (cd build && node build2.mjs ~/iMedu/assets/tana | tail -1); python3 t/mat2.py
