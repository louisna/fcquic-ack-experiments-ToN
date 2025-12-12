#!/bin/bash

npf local:Multicast --test ./file-transfer.npf\
    --cluster server=louisna@amd165.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    proxy=louisna@amd160.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd161.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd162.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd158.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd132.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    --cluster-autosave\
    --variables DEBUG=0\
    "PURE_UDP={0}"\
    CPUSUM=1\
    "MULTICAST={1}"\
    "TIMER={10}"\
    "PROTO=FCQUIC"\
    "NB_CLIENTS=15"\
    "POISSON={0}"\
    "PACING=0"\
    "PROBE_PATH=0"\
    "NTHREADS={10}"\
    CWIN=cubic\
    SENDMMSG=0\
    "FBDELAY={100000}"\
    "NB_CONTROLLERS={32,24}"\
    BYTES=1000000000\
    FLOWCONTROL=1000000000000\
    "LOSS={0}"\
    --show-files --show-cmd\
    --single-output res-10-12-test-fcquic-10-ctl-itd-3.csv\
    --config n_runs=1\
    --no-graph\
    --force-retest