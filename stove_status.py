import argparse
import asyncio
import sys

import httpx
from pyecoforest.api import EcoforestApi

def parse_args():
    parser = argparse.ArgumentParser(description="Query Ecoforest stove status")
    parser.add_argument("--ip", required=True, help="Stove IP address or URL")
    parser.add_argument("--username", required=True, help="Username for authentication")
    parser.add_argument("--password", required=True, help="Password for authentication")
    return parser.parse_args()

def format_value(value):
    # Print enums as their name, otherwise as is
    if hasattr(value, "name"):
        return value.name
    return value

async def main():
    args = parse_args()
    host = args.ip
    if not host.startswith("http://") and not host.startswith("https://"):
        host = f"https://{host}"
    api = EcoforestApi(
        host=host,
        auth=httpx.BasicAuth(args.username, args.password)
    )
    try:
        device = await api.get()
    except Exception as e:
        print("Error connecting to the stove:")
        print(f"  {type(e).__name__}: {e}", file=sys.stderr)
        print("Make sure the IP address includes the correct protocol (http:// or https://) and is reachable.", file=sys.stderr)
        sys.exit(1)

    print("Ecoforest Stove Status:")
    for field in device.__dataclass_fields__:
        value = getattr(device, field)
        if value is not None:
            print(f"  {field}: {format_value(value)}")

if __name__ == "__main__":
    asyncio.run(main())