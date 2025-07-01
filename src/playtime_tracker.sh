#!/bin/bash

. /mnt/mod/ctrl/configs/functions &>/dev/null 2>&1
progdir=$(cd $(dirname "$0"); pwd)

program="python3 ${progdir}/playtime_tracker/main.py"
log_file="${progdir}/playtime_tracker/log.txt"

$program > "$log_file" 2>&1
