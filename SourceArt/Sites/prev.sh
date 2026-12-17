# bash prev.sh <district> <variant> [--night]
SP="G:/Overbuild/Overbuilder/Saved/Previews"
"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" -b --factory-startup --python run_sites.py -- $1 $2 --preview "$SP/$1$2" $3 $4 2>&1 | grep -E "RESULT|Error|Traceback|line [0-9]+" | head -8
