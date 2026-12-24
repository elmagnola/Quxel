#!/bin/sh

# MYPATH - path to quxel python source
MAIN=__main__.py
MYPATH="${0%/*}"
cd $MYPATH

# compile MO files, usable for testing tanslations
NAME=quxel
for L in locale/??; do
    if [ -e $L/LC_MESSAGES/$NAME.po ]; then
        msgfmt $L/LC_MESSAGES/$NAME.po -o $L/LC_MESSAGES/$NAME.mo
    fi
done

# run quxel
#python3 –m compileall $MAIN &
python3 $MAIN &

