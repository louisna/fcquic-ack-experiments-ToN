#!/bin/bash
tail -n +5 $1 > test.avi
head -n -1 test.avi > test2.avi