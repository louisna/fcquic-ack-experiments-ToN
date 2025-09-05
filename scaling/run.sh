#!/bin/bash

npf local:Multicast --test ./file-transfer.npf\
    --cluster server=louisna@amd224.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    proxy=louisna@amd242.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd215.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd214.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd236.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd222.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    --cluster-autosave\
    --variables DEBUG=0 "TIMER={10}"\
    "NB_CLIENTS={30}"\
    "PURE_UDP={0}"\
    CPUSUM=1\
    "PACING=0"\
    "PROBE_PATH=0"\
    "ACK_ELICIT={0}"\
    "NTHREADS={10}"\
    "MULTICAST={1}"\
    CWIN=cubic\
    SENDMMSG=0\
    "FBDELAY={1000}"\
    BYTES=1000000000\
    FLOWCONTROL=1000000000\
    --show-files --show-cmd\
    --single-output results-init.csv\
    --config n_runs=1\
    --force-retest
