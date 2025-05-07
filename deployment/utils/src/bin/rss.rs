use chrono;
use clap::Parser;
use reqwest;
use std::{io::Write, time};
use tokio::net::UnixDatagram;
use url;

type Result<T> = std::result::Result<T, Box<dyn std::error::Error>>;

// Filename we are using to notify the transport protocol.
const OUT_FILENAME: &str = "/home/louisna/rss_feed/rss-feed.xml";

// Path where the socket will bind.
const UNIX_SOCK_BIND_PATH: &str = "/tmp/rss-bind-feed";

#[derive(Parser)]
struct Args {
    /// URL of the RSS feed.
    rss_url: url::Url,

    /// Path to the sending unix path.
    unix_path: String,
}

#[tokio::main]
async fn main() -> Result<()> {
    let args = Args::parse();

    // First remove the unix path because of an older run.
    let _ = std::fs::remove_file(UNIX_SOCK_BIND_PATH);

    let socket = UnixDatagram::bind(UNIX_SOCK_BIND_PATH)?;

    let mut last_poll = chrono::Local::now();
    let sleep_duration = time::Duration::from_secs(5);
    let mut req_i = 0;

    loop {
        println!("Making a new request: {req_i}");
        req_i += 1;

        // Get the RSS feed from curl.
        let mut request =
            reqwest::Request::new(reqwest::Method::GET, args.rss_url.as_str().parse().unwrap());

        let date_format = last_poll.format("%a, %d %b %Y %H:%M:%S GMT").to_string();
        // request
        //     .headers_mut()
        //     .insert("If-Modified-Since", date_format.parse().unwrap());

        let client = reqwest::Client::new();
        match client.execute(request).await {
            Ok(resp) => handle_response(resp, &args.unix_path, &socket).await?,
            Err(e) => println!("Error from execute response: {:?}", e),
        };

        // println!("The response is: {:?} {:?}", response.as_ref().unwrap().status(), response.as_ref().unwrap().headers());
        // let rss_feed = response.unwrap().text().await.unwrap();

        // Parse the feed into XML.
        // let doc = roxmltree::Document::parse(&rss_feed).unwrap();
        // // Try to get the modification date for each entry.
        // for elem in doc.descendants() {
        //     if elem.has_tag_name("entry") {
        //         for child in elem.children() {
        //             if child.has_tag_name("updated") {
        //                 if let Some(date) = child.text() {
        //                     if let Ok(date) = dateparser::parse(date) {
        //                         let newer = date > last_poll;
        //                         if newer {
        //                             // println!("{:?}", &rss_feed[elem.range()]);
        //                             // println!("\n\n\n");
        //                         }
        //                     }
        //                 }
        //             }
        //         }
        //     }
        // }
        last_poll = chrono::Local::now();

        std::thread::sleep(sleep_duration);
    }
}

async fn handle_response(
    response: reqwest::Response,
    to_sockaddr: &str,
    socket: &UnixDatagram,
) -> Result<()> {
    let status = response.status();
    println!("Received status: {:?}", status);
    if status == 200 {
        // Read the text and send to the flexicast flow the filename.
        let rss_feed = response.text().await?;

        // Save the content to the filename.
        let mut file = std::fs::File::create(OUT_FILENAME)?;
        file.write(rss_feed.as_bytes())?;

        // Send the content to the socket address.
        let filename = "/rss_feed/rss-feed.xml".as_bytes();
        // let filename = OUT_FILENAME.as_bytes();
        let sent = socket.send_to(filename, to_sockaddr).await;
        println!("RESULT of SENT={:?}", sent);
        let sent = sent?;
        if sent != OUT_FILENAME.as_bytes().len() && false {
            return Err(format!(
                "Cannot send the full RSS filename: {} vs {}",
                sent,
                OUT_FILENAME.as_bytes().len()
            )
            .into());
        }

        println!("Sent to {:?} the content: {:?}", to_sockaddr, OUT_FILENAME);
        Ok(())
    } else if status == 304 {
        // No new content, return without error.
        Ok(())
    } else {
        Err(format!("Status code: {:?}", status).into())
    }
}
