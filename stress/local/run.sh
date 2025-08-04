#!/bin/bash

sudo -E \
    /home/louisna/quoack-experiments/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={10}"\
    TCPDUMP_GRANULARITY=1\
    BYTES=100000000\
    SHAPING=0\
    BANDWIDTH=20\
    PROXY=0\
    CWND=cubic\
    FBDELAY=10000\
    FLOWCONTROL=1000000\
    LOSSES={0}\
    --config n_runs=1 --show-cmd\
    --single-output output-loss-0.csv\
    --tags fcquic\
    --force-retest
