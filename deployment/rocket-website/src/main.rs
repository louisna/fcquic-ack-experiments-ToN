use rocket::fs::TempFile;
use std::time;

#[macro_use]
extern crate rocket;

#[post("/gstlog", data = "<file>")]
async fn post_gst_log(mut file: TempFile<'_>) -> std::io::Result<()> {
    // Create a new filename based on the time.
    let new_filename = format!(
        "gst_log_{}.log",
        time::SystemTime::now()
            .duration_since(time::SystemTime::UNIX_EPOCH)
            .unwrap()
            .as_millis()
    );
    file.persist_to(new_filename).await?;

    Ok(())
}

#[post("/video", data = "<file>")]
async fn post_avi(mut file: TempFile<'_>) -> std::io::Result<()> {
    // First check that the file has the correct extension.
    // let ext = file.content_type().and_then(|ct| ct.extension());
    // if !ext.is_some_and(|ext| ext.as_str() == "avi") {
    //     println!("NO GOOD HERE: {:?} while {:?}", ext, file);
    //     return Ok(()); // TODO: how to change with a better error.
    // }

    println!("{:?}", file);

    // Create a new filename based on the time.
    let new_filename = format!(
        "video_{}.avi",
        time::SystemTime::now()
            .duration_since(time::SystemTime::UNIX_EPOCH)
            .unwrap()
            .as_millis()
    );
    file.persist_to(new_filename).await?;

    Ok(())
}

#[launch]
fn focket() -> _ {
    rocket::build().mount("/", routes![post_gst_log, post_avi])
}
