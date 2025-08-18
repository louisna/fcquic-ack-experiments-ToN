#!/bin/bash

sudo -E \
    /etinfo/users2/louisna/fc-file-transfer/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={10}"\
    TCPDUMP_GRANULARITY=1\
    BYTES=60000000\
    SHAPING=0\
    PROXY=0\
    NORM_ROBUST_FACTOR=20\
    CWND=cubic\
    LOSSES={1}\
    --config n_runs=1 --show-cmd\
    --single-output output-loss-1.csv\
    --tags norm_vs_fcquic\
    --force-retest
