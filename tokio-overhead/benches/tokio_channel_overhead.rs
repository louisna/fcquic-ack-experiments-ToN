use criterion::{BenchmarkId, Criterion, criterion_group, criterion_main};
use tokio::runtime::Builder;

use tokio_overhead::SimpleBenchmark;

fn criterion_benchmark(c: &mut Criterion) {
    let mut group = c.benchmark_group("channel");
    for nb_layers in [1, 10, 100, 1000, 10_000].iter() {
        group.bench_function(BenchmarkId::from_parameter(nb_layers), |b| {
            b.to_async(
                Builder::new_multi_thread()
                    .worker_threads(10)
                    .build()
                    .unwrap(),
            )
            .iter_batched_ref(
                || SimpleBenchmark::new(*nb_layers, 1),
                |v| SimpleBenchmark::run2(v.take_tx(), v.take_rx()),
                criterion::BatchSize::SmallInput,
            );
        });
    }
    group.finish();
}

criterion_group!(benches, criterion_benchmark);
criterion_main!(benches);
