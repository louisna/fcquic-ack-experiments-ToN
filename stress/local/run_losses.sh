#!/bin/bash

sudo -E \
    /home/louisna/quoack-experiments/venv/bin/npf-compare\
    local:Multicast --test transfer.npf\
    --variables "NB_CLIENTS={10}"\
    TCPDUMP_GRANULARITY=1\
    BYTES=200000\
    SHAPING=0\
    PROXY=0\
    CWND=cubic\
    LOSSES={10}\
    --config n_runs=1 --show-cmd\
    --single-output output-loss-test.csv\
    --tags fcquic\
    --force-retest
