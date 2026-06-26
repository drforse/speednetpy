#!/usr/bin/env python3
import argparse
import sys
import time
import urllib.error
import urllib.request


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Measures URL download performance with sequential requests and reports "
            "TTFB, body download time, and throughput in MB/s and Mbps."
        )
    )
    parser.add_argument("url", help="URL of the file to download (for example, a large image)")
    parser.add_argument(
        "-n",
        "--requests",
        type=int,
        default=10,
        help="Number of sequential requests (default: 10)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=90.0,
        help="Timeout per request in seconds (default: 90)",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=64 * 1024,
        help="Read size per socket read in bytes (default: 65536)",
    )
    return parser.parse_args()


def download_once(url: str, timeout: float, chunk_size: int) -> tuple[int, float, float, float]:
    start = time.perf_counter()
    with urllib.request.urlopen(url, timeout=timeout) as response:
        headers_received = time.perf_counter()

        total_bytes = 0
        while True:
            chunk = response.read(chunk_size)
            if not chunk:
                break
            total_bytes += len(chunk)

    end = time.perf_counter()

    ttfb = headers_received - start
    download_time = end - headers_received
    total_time = end - start
    return total_bytes, ttfb, download_time, total_time


def main() -> int:
    args = parse_args()

    if args.requests <= 0:
        print("Error: request count must be greater than 0", file=sys.stderr)
        return 2

    if args.chunk_size <= 0:
        print("Error: chunk size must be greater than 0", file=sys.stderr)
        return 2

    total_bytes = 0
    total_time_sum = 0.0
    total_ttfb_sum = 0.0
    total_download_time_sum = 0.0

    print(f"Starting measurement: {args.requests} sequential requests to {args.url}")

    for i in range(1, args.requests + 1):
        try:
            bytes_count, ttfb, download_time, total_time = download_once(
                args.url,
                args.timeout,
                args.chunk_size,
            )
        except urllib.error.URLError as exc:
            print(f"Request #{i} failed: {exc}", file=sys.stderr)
            return 1
        except Exception as exc:  # Defensive fallback for unexpected runtime issues.
            print(f"Unexpected error in request #{i}: {exc}", file=sys.stderr)
            return 1

        total_bytes += bytes_count
        total_ttfb_sum += ttfb
        total_download_time_sum += download_time
        total_time_sum += total_time

        req_download_speed_mb_s = (bytes_count / 1_000_000) / download_time if download_time > 0 else 0.0
        req_download_speed_mbps = req_download_speed_mb_s * 8
        print(
            f"#{i:02d}: total={total_time:.4f}s, ttfb={ttfb:.4f}s, "
            f"download={download_time:.4f}s, bytes={bytes_count}, "
            f"body_speed={req_download_speed_mb_s:.3f} MB/s ({req_download_speed_mbps:.3f} Mbps)"
        )

    average_total_time = total_time_sum / args.requests
    average_ttfb = total_ttfb_sum / args.requests
    average_download_time = total_download_time_sum / args.requests

    speed_total_mb_s = (total_bytes / 1_000_000) / total_time_sum if total_time_sum > 0 else 0.0
    speed_total_mbps = speed_total_mb_s * 8
    speed_body_mb_s = (
        (total_bytes / 1_000_000) / total_download_time_sum if total_download_time_sum > 0 else 0.0
    )
    speed_body_mbps = speed_body_mb_s * 8

    print("\nResults:")
    print(f"- Average total request time: {average_total_time:.4f} s")
    print(f"- Average TTFB: {average_ttfb:.4f} s")
    print(f"- Average body download time: {average_download_time:.4f} s")
    print(f"- Total downloaded data: {total_bytes} bytes ({total_bytes / 1_000_000:.3f} MB)")
    print(
        f"- End-to-end speed (bytes / total time): "
        f"{speed_total_mb_s:.3f} MB/s ({speed_total_mbps:.3f} Mbps)"
    )
    print(
        f"- Body-only speed (bytes / download time): "
        f"{speed_body_mb_s:.3f} MB/s ({speed_body_mbps:.3f} Mbps)"
    )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
