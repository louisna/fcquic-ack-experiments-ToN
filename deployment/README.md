# Deploying Flexicast QUIC for IETF mirroring.

This document specifies the steps to deploy a real Flexicast QUIC server for file transfer applications, running atop Automatic Multicast Tunneling (AMT).

## First steps to use AMT.

I first need to create a tun interface:

```
ip tuntap add mode tun tun0
```

Add an address to it and a route towards the source.
We add the address to the bridge?

```
ip addr add 10.55.1/24 dev tun0 brd +
ip route add 162.250.138.201 dev tun0
```

And finally we can start the AMT gateway and the mcrx.

```
./amtgwd -d -a 162.250.136.101 -c tun0
./mcrx-check -g 232.162.250.141 -p 1234 -s 162.250.138.201 -c 0 -d 0 -v -i tun0
```

## Get all IETF documents.

```
rsync -avz --delete rsync.rfc-editor.org::rfcs ~/ietf
```

The total is more than 4 GB.

### Synchronize the updates.

I think that the best way to do this is by using a cron. Then I have a backup program that checks the changes in the document and outputs them. In the end, the goal of this process is to send to the flexicast flow the paths of the files that changed since the last rsync.