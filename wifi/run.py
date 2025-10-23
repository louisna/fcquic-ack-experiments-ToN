import argparse
import dataclasses
import yaml
import os
from threading import Thread
from typing import *
import time

PATH: str = "~/multicast-quic"
RUST_LOG_SRC: str = "error"
RUST_LOG_RECV: str = "error"
FLOWCONTROL: int = 1000000000
CWND: str = "cubic"
FALLBACK_DELAY: int = "500"

@dataclasses.dataclass
class Node:
    is_local: bool
    ssh_name: str
    ip: str
    id: int


def read_config(config):
    with open(config) as fd:
        data = yaml.safe_load(fd)
    
    receivers = list()
    for i, line in enumerate(data["receivers"]):
        receiver = Node(False, line["ssh_name"], line["ip"], i)
        receivers.append(receiver)
    
    source = Node(False, data["source"][0]["ssh_name"], data["source"][0]["ip"], -1)

    return source, receivers


def ssh_cmd(host, cmd, wait=False):
    full_cmd = f"ssh {host} '{cmd}'"
    if wait:
        full_cmd += " &"
    print("Full command:", full_cmd)
    os.system(full_cmd)


def single_run(source: Node, receivers: List[Node], unicast: bool, size: int, nb_recv: int, timer: int, repeat_id: int):
    # Remove the file.
    for i in range(nb_recv):
        ssh_cmd(receivers[i].ssh_name, "rm data.data &> /dev/null")
    
    # Kill iperf.
    for i in range(nb_recv):
        ssh_cmd(receivers[i].ssh_name, "pkill fc- && pkill quiche-client && pkill tcpdump")
    ssh_cmd(source.ssh_name, "pkill fc- && pkill quiche-server")

    time.sleep(3)

    # Get tcpdump output files.
    tcpdump_output = f"fcquic.pcap"

    # Start the source.
    cmd = f"dd if=/dev/zero of=data.data bs={size} count=1"
    ssh_cmd(source.ssh_name, cmd)
    # Also copy the file for nginx.
    cmd = f"cp data.data /data/data.data"
    ssh_cmd(source.ssh_name, cmd)
    time.sleep(2)
    
    # Start tcpdump.
    cmd = f"sudo tcpdump -s 60 -w {tcpdump_output}"
    ssh_cmd(source.ssh_name, cmd, wait=True)

    if unicast:
        nb_servers = 1
        # Run a different server each time. This is ugly.
        for i in range(nb_servers):
            cmd = f"{PATH}/target/release/quiche-server --cert {PATH}/apps/src/bin/cert.crt --key {PATH}/apps/src/bin/cert.key --listen {source.ip}:{4787 + i} --root . --disable-gso &> log-server-{i}.log"
            ssh_cmd(source.ssh_name, cmd, wait=True)
    else:
        cmd = f'QLOGDIR="." RUST_LOG={RUST_LOG_SRC} {PATH}/target/release/fc-flow-file-transfer --src {source.ip}:4678 --fc-timer {timer} --cert-path {PATH}/apps/src/bin/ --mc-addr 239.239.239.35:4444 --ctl-ack-delay 0 --fc-cwnd {CWND} --transfer-kind file,file,data.data --unicast --flexicast --initial-fc-flow {FLOWCONTROL} --wait {nb_recv} --mc-src-addr {source.ip}:4443 --fall-back-delay {FALLBACK_DELAY} &> log.log'
        ssh_cmd(source.ssh_name, cmd, wait=True)
    time.sleep(3)

    # Start the receivers.
    for i in range(nb_recv):
        if unicast:
            cmd = f'QLOGDIR="." {PATH}/target/release/quiche-client http://{source.ip}:{4787 + (i % nb_servers)}/data.data --no-verify --dump-responses . &> log.log'
        else:
            cmd = f'QLOGDIR="." RUST_LOG={RUST_LOG_RECV} {PATH}/target/release/fc-recv-file-transfer -l 0.0.0.0 https://{source.ip}:4678/data.data --flow-control {FLOWCONTROL} --flexicast --transfer-kind file,file,. &> log.log'
        ssh_cmd(receivers[i].ssh_name, cmd, wait=True)

    print("Finished starting receivers threads.")

    time.sleep(40)
    
    # Kill the receiver threads and get the output.
    for i in range(nb_recv):
        ssh_cmd(receivers[i].ssh_name, "pkill fc-")
        ssh_cmd(receivers[i].ssh_name, "pkill quiche-client")
        ssh_cmd(receivers[i].ssh_name, "pkill tcpdump")
    ssh_cmd(source.ssh_name, "pkill fc-")
    ssh_cmd(source.ssh_name, "pkill quiche-server")
    ssh_cmd(source.ssh_name, "sudo pkill tcpdump")

    # Get the sqlog output.
    dirname = f"res-{unicast}-{size}-{nb_recv}-{timer}-{repeat_id}"
    os.system(f"rm -rf {dirname}")
    os.makedirs(dirname, exist_ok=True)
    for i in range(nb_recv):
        cmd = f"scp {receivers[i].ssh_name}:'~/*.sqlog' {dirname}/qlog-{i}.sqlog"
        os.system(cmd)
        cmd = f"scp {receivers[i].ssh_name}:'~/log.log' {dirname}/log-{i}.log"
        os.system(cmd)

        # Remove last line of qlog.
        os.system(f"sed -i '$ d' {dirname}/qlog-{i}.sqlog")

        # Remove the QLOG from the receiver then.
        cmd = "rm *.sqlog"
        ssh_cmd(receivers[i].ssh_name, cmd)

        cmd = "rm *.log"

    cmd = f"scp {source.ssh_name}:'~/*.log' {dirname}/"
    os.system(cmd)
    cmd = f"scp {source.ssh_name}:'~/*.sqlog' {dirname}/"
    os.system(cmd)

    # Finally, get the tcpdump pcap.
    cmd = f"scp {source.ssh_name}:{tcpdump_output} {dirname}/source.pcap"
    os.system(cmd)

    cmd = f"rm *.sqlog"
    ssh_cmd(source.ssh_name, cmd)
    cmd = f"rm *.log"
    ssh_cmd(source.ssh_name, cmd)
    cmd = f"sudo rm {tcpdump_output}"
    ssh_cmd(source.ssh_name, cmd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config", help="Path to the configuration, YAML file")

    args = parser.parse_args()

    source, receivers = read_config(args.config)
    # single_run(source, receivers, True, 100000000, 5)
    for i in range(1, 5):
        for unicast in [False, True]:
            for repeat_id in range(3):
                if unicast: d = 0
                else: d = 0
                single_run(source, receivers, unicast, 20000000, i, d, repeat_id=repeat_id)
            time.sleep(10)
    #time.sleep(10)
    #single_run(source, receivers, False, 100000000, 2)
    #time.sleep(10)
    # single_run(source, receivers, True, 100000000, 1)
    #single_run(source, receivers, False, 100000000, 1)
