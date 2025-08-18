#!/bin/bash

sudo -E \
    /etinfo/users2/louisna/fc-file-transfer/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={10}"\
    TCPDUMP_GRANULARITY=1\
    BYTES=100000000\
    SHAPING=0\
    BANDWIDTH=20\
    PROXY=0\
    CWND=cubic\
    FBDELAY=100\
    FLOWCONTROL=1000000\
    NORM_ROBUST_FACTOR=20\
    LOSSES={0}\
    --config n_runs=1 --show-cmd\
    --single-output output-perf.csv\
    --tags fcquic\
    --force-retest\
