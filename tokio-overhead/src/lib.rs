use std::{error::Error};

use tokio::sync::mpsc;

type Result<T> = std::result::Result<T, Box<dyn Error>>;

pub async fn run(max_nb_layers: u32, branching_factor: u64, nb_repeat: u64, channel_size: usize) {
    let (tx, rx) = mpsc::channel(channel_size);
    
    let sink_task = tokio::spawn(async move {
        sink(rx, nb_repeat, branching_factor.pow(max_nb_layers).try_into().unwrap()).await.unwrap();
    });

    let mut preceding = vec![tx];
    for i in 0..max_nb_layers {
        let mut new_preceding = Vec::new();
        for (idx, preceding_tx) in preceding.iter().enumerate() {
            for j in 0..branching_factor {
                let index = idx * branching_factor as usize + j as usize;
                let (new_tx, new_rx) = mpsc::channel(channel_size);
    
                new_preceding.push(new_tx.clone());
                let tx_cloned = preceding_tx.clone();
                tokio::spawn(async move {
                    if i == max_nb_layers - 1 {
                        source(nb_repeat, index, tx_cloned).await;
                    } else {
                        middle(new_rx, tx_cloned).await;
                    }
                });
            }
        }
        preceding = new_preceding;
    }

    sink_task.await.unwrap();
}

async fn sink(mut rx: mpsc::Receiver<usize>, nb_repeat: u64, nb_src: u64) -> Result<()> {
    let mut ids = vec![0u64; nb_src as usize];

    let mut nb_complete = 0;

    let limit = 100;
    let mut buffer = Vec::new();
    // let start = time::Instant::now();
    loop {
        let _n = rx.recv_many(&mut buffer, limit).await;

        for msg in buffer.drain(..) {
            ids[msg] += 1;
            if ids[msg] == nb_repeat {
                nb_complete += 1;
            }
        }

        if nb_complete == nb_src {
            break;
        }
    }

    // let end = time::Instant::now();
    // println!("Took {:?} ms", end.duration_since(start).as_millis());
    
    Ok(())
}

async fn middle(mut rx: mpsc::Receiver<usize>, tx: mpsc::Sender<usize>) {
    loop {
        if let Some(msg) = rx.recv().await {
            let _ = tx.send(msg).await.unwrap();
        }
    }
}

async fn source(nb_repeat: u64, id: usize, tx: mpsc::Sender<usize>) {
    for _ in 0..nb_repeat {
        let _ = tx.send(id).await.unwrap();
    }
}

pub struct SimpleBenchmark {
    pub tx: Option<mpsc::Sender<usize>>,
    pub rx: Option<mpsc::Receiver<usize>>,
}

impl SimpleBenchmark {
    pub fn new(nb_layers: u32, channel_size: usize) -> Self {
        let (tx, rx) = mpsc::channel(channel_size);

        let mut current_tx = tx;

        // Start intermediate layers.
        for _ in 0..nb_layers - 1 {
            let (tx_new, rx_new) = mpsc::channel(channel_size);
            tokio::spawn(async move {
                middle(rx_new, current_tx.clone()).await;
            });
            current_tx = tx_new;
        }

        Self {
            rx: Some(rx),
            tx: Some(current_tx),
        }
    }

    pub fn take_tx(&mut self) -> mpsc::Sender<usize> {
        self.tx.take().unwrap()
    }

    pub fn take_rx(&mut self) -> mpsc::Receiver<usize> {
        self.rx.take().unwrap()
    }

    pub async fn run2(tx: mpsc::Sender<usize>, mut rx: mpsc::Receiver<usize>) {
        tx.send(0).await.unwrap();
        rx.recv().await.unwrap();
    }
}