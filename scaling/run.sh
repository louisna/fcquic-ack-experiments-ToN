#!/bin/bash

npf-compare local:Multicast --test ./file-transfer.npf\
    --cluster server=louisna@amd023.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    proxy=louisna@amd006.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd025.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd005.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd022.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd026.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    --cluster-autosave\
    --variables DEBUG=0 "TIMER={0}"\
    "NB_CLIENTS={40}"\
    "PURE_UDP={0}"\
    CPUSUM=1\
    "PACING=0"\
    "PROBE_PATH=0"\
    "ACK_ELICIT={0}"\
    "NTHREADS={10}"\
    "MULTICAST={1}"\
    SENDMMSG=0\
    CCA=500000\
    FLOWCONTROL=10000000000\
    --show-files --show-cmd\
    --single-output results-disabled-0.csv\
    --config n_runs=1\
    --variables V=3\
    --force-retest
