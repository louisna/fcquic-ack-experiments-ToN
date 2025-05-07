#!/bin/bash

# Build the docker of the Flexicast QUIC source.
docker build -t fcquic -f $FC_DOCKERFILE .

# Start the Flexicast QUIC source by overriding the entrypoint.
docker run --entrypoint "$FC_APP_ENTRYPOINT" -v $FC_CERTS:/certs -v $RSS_SHARED_DIR:/rss_feed -p $FC_SRC_PORT:$FC_SRC_PORT/udp fcquic -d --env-file .env

# Start the AMT Relay instance.
$AMT_RELAY_PATH/amtrelayd -c $AMT_IF -r $AMT_IP -a $AMT_IP &

# Start the RSS feed loader.
cargo run --bin $RSS_APP_NAME --manifest-path $RSS_APP_PATH --release -- $RSS_FEED_URL $RSS_SHARED_DIR/RSS_SOCKET_NAME