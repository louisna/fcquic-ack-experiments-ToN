#!/bin/bash

npf local:Multicast --test ./file-transfer.npf\
    --cluster server=louisna@amd010.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    proxy=louisna@amd019.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd005.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd012.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd024.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd011.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    --cluster-autosave\
    --variables DEBUG=0\
    "PURE_UDP={0}"\
    CPUSUM=1\
    "MULTICAST={1}"\
    "PROTO=FCQUIC"\
    "PACING=0"\
    "TIMER={adaptive}"\
    "NB_CLIENTS={10}"\
    "PROBE_PATH=0"\
    "ALPHA_PARETO={14}"\
    "NTHREADS={20}"\
    "CCA={cubic}"\
    "ACK_DELAY_UPDATE={100}"\
    SENDMMSG=0\
    "FBDELAY={10000000}"\
    ADD_DELAY=0\
    "NB_CONTROLLERS={5}"\
    "MAX_ACK_RATE={100000000}"\
    BYTES=1000000000\
    FLOWCONTROL=1000000000000\
    --show-files --show-cmd\
    --single-output res-03-12-fcquic-perf-0-10.csv\
    --config n_runs=1\
    --no-graph\
    --force-retest