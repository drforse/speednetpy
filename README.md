# speednetpy

A script for measuring download performance from a specified URL.

It sends sequential requests to the same address, waits for each response to complete, and calculates:
- total request time (`total_time`);
- time to first byte (`TTFB`, approximated at response open/headers stage);
- body download time (`download_time`);
- total downloaded data volume;
- end-to-end and body-only speed in `MB/s` and `Mbps`.

## Requirements

- Python 3.9+ (any modern Python 3 version should work)
- No extra libraries are required (standard library only)

## Run

Basic run (10 requests by default):

```bash
python speednetpy.py "https://example.com/heavy-image.jpg"
```

Custom request count, timeout, and chunk size:

```bash
python speednetpy.py "https://example.com/heavy-image.jpg" --requests 10 --timeout 30 --chunk-size 65536
```

## Output

For each request:
- request number;
- total time (`total`);
- approximate `TTFB`;
- body download time (`download`);
- response size in bytes;
- body-only speed in `MB/s` and `Mbps`.

At the end:
- average total request time;
- average `TTFB`;
- average body download time;
- total data volume;
- end-to-end speed: `bytes / total_time` in `MB/s` and `Mbps`;
- body-only speed: `bytes / download_time` in `MB/s` and `Mbps`.

## Notes

- `MB/s` uses decimal units (`1 MB = 1,000,000 bytes`).
- `Mbps` is derived from `MB/s` as `Mbps = MB/s * 8`.
- `TTFB` here is an approximation based on when `urlopen(...)` returns and headers are available.
- For more stable results, use a sufficiently large file (for example, a heavy image or another large static resource).
- If a request fails (timeout, unavailable URL, etc.), the script exits with an error message.
