use clap::Parser;
use socket2::{Domain, Socket, Type};
use std::net::{IpAddr, Ipv4Addr, SocketAddr, SocketAddrV4};

#[derive(Parser)]
struct Args {
    /// Multicast address to listen to.
    mc_addr: SocketAddr,

    /// Local IP address.
    local_ip: IpAddr,

    /// Number of receivers, used to infer the addresses.
    n: usize,
}

fn main() {
    let args = Args::parse();

    let socket = Socket::new(Domain::IPV4, Type::DGRAM, None).unwrap();
    socket.bind(&args.mc_addr.into()).unwrap();

    let mut buf = Vec::with_capacity(2000);

    let addresses: Vec<_> = (0..args.n)
        .map(|i| {
            SocketAddr::V4(SocketAddrV4::new(
                Ipv4Addr::new(10, 7, i as u8 + 2, 2),
                args.mc_addr.port(),
            ))
        })
        .collect();

    loop {
        match socket.recv_from(buf.spare_capacity_mut()) {
            Ok((len, _)) => {
                unsafe {
                    buf.set_len(len);
                }
                // Copy the bytes to each destination.
                addresses
                    .iter()
                    .for_each(|addr|{
                        socket.send_to(&buf[..len], &(*addr).into()).unwrap();
                    });
                unsafe {
                    buf.set_len(0);
                }
            }
            Err(e) => eprintln!("Error: {:?}", e),
        }
    }
}
