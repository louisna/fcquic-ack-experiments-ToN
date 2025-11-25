#!/bin/bash

npf local:Multicast --test ./file-transfer.npf\
    --cluster server=louisna@amd193.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    proxy=louisna@amd187.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd102.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd195.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd192.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    client=louisna@amd194.utah.cloudlab.us:/tmp/,nic=2,nfs=0\
    --cluster-autosave\
    --variables DEBUG=0\
    "NB_CLIENTS={20}"\
    "PURE_UDP={0}"\
    CPUSUM=1\
    "PACING=0"\
    "PROBE_PATH=0"\
    "NTHREADS={10}"\
    CWIN=cubic\
    SENDMMSG=0\
    "FBDELAY={1000}"\
    "NB_CONTROLLERS={2}"\
    BYTES=1000000000\
    FLOWCONTROL=1000000000000\
    --show-files --show-cmd\
    --single-output res-21-11-test-fcquic.csv\
    --config n_runs=1\
    --tags fcquic\
    --force-retest
