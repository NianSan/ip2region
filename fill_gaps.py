import argparse
import ipaddress
import tempfile
from pathlib import Path

GAP_REGION = "0"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate and fill gaps in IPv4 source data.")
    parser.add_argument("--src", type=Path, default=Path("ipv4_source.txt"))
    parser.add_argument(
        "--dst",
        type=Path,
        default=Path(tempfile.gettempdir()) / "ipv4_full.txt",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    segments: list[tuple[int, int, str, int]] = []

    for line_no, raw in enumerate(args.src.read_text(encoding="utf-8-sig").splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|", 2)
        if len(parts) < 3:
            raise ValueError(f"第 {line_no} 行格式错误: {line}")
        sip = int(ipaddress.IPv4Address(parts[0].strip()))
        eip = int(ipaddress.IPv4Address(parts[1].strip()))
        if sip > eip:
            raise ValueError(f"第 {line_no} 行起始 IP 大于结束 IP: {line}")
        segments.append((sip, eip, parts[2].strip(), line_no))

    if not segments:
        raise ValueError(f"源文件 {args.src} 中没有有效网段")

    segments.sort(key=lambda x: x[0])

    filled: list[tuple[int, int, str]] = []
    for i, (sip, eip, region, line_no) in enumerate(segments):
        if i > 0:
            prev_eip = segments[i - 1][1]
            if sip <= prev_eip:
                raise ValueError(
                    f"第 {line_no} 行存在重叠 IP 段: "
                    f"{ipaddress.IPv4Address(sip)}-{ipaddress.IPv4Address(eip)} "
                    f"(前一段结束于 {ipaddress.IPv4Address(prev_eip)})"
                )
            if sip > prev_eip + 1:
                filled.append((prev_eip + 1, sip - 1, GAP_REGION))
        filled.append((sip, eip, region))

    merged: list[tuple[int, int, str]] = []
    for sip, eip, region in filled:
        if merged and merged[-1][2] == region and merged[-1][1] + 1 == sip:
            prev_s, _, _ = merged[-1]
            merged[-1] = (prev_s, eip, region)
        else:
            merged.append((sip, eip, region))

    lines = [
        f"{ipaddress.IPv4Address(s)}|{ipaddress.IPv4Address(e)}|{r}"
        for s, e, r in merged
    ]
    args.dst.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"相邻接通完成: 原始 {len(segments)} 段 -> 输出 {len(merged)} 段 -> {args.dst}")


if __name__ == "__main__":
    main()
