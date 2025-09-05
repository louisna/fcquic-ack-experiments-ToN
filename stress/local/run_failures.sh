#!/bin/bash

sudo -E \
    /etinfo/users2/louisna/fc-file-transfer/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS=10"\
    TCPDUMP_GRANULARITY=1\
    TCPDUMP=1\
    BYTES=50000000\
    SHAPING=0\
    PROXY=0\
    CWND=cubic\
    LOSSES={0}\
    FLOWCONTROL=1000000\
    MC_FAILURE=1\
    BANDWIDTH=20\
    --config n_runs=1 --show-cmd\
    --single-output output-failure-single-failure.csv\
    --tags norm_vs_fcquic\
    --force-retest\
