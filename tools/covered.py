"""Writes how much of Apple's $99 fee GitHub Sponsors has covered into index.html ("So far <n> of 99 are covered", a data-keep span, so every language shows it).
Covered: one-time sponsorships of the last 12 months plus 12 × the active monthly ones, at most 99.
Needs GH_TOKEN: a classic token of the sponsored account with only the read:user scope."""
import json, re, subprocess
from datetime import datetime, timedelta, timezone

Q = """{ viewer {
  sponsorsActivities(first:100, period:ALL, actions:[NEW_SPONSORSHIP]) { nodes { timestamp sponsorsTier { monthlyPriceInDollars isOneTime } } }
  sponsorshipsAsMaintainer(first:100, activeOnly:true) { nodes { tier { monthlyPriceInDollars isOneTime } } } } }"""


def covered(data):
    v = data["data"]["viewer"]
    since = datetime.now(timezone.utc) - timedelta(days=365)
    once = sum(n["sponsorsTier"]["monthlyPriceInDollars"] for n in v["sponsorsActivities"]["nodes"]
               if n["sponsorsTier"] and n["sponsorsTier"]["isOneTime"]
               and datetime.fromisoformat(n["timestamp"].replace("Z", "+00:00")) > since)
    monthly = sum(n["tier"]["monthlyPriceInDollars"] for n in v["sponsorshipsAsMaintainer"]["nodes"]
                  if n["tier"] and not n["tier"]["isOneTime"])
    return min(99, once + 12 * monthly)


def main():
    data = json.loads(subprocess.check_output(["gh", "api", "graphql", "-f", f"query={Q}"]))
    n = covered(data)
    s = open("index.html").read()
    t, found = re.subn(r"(So far <span data-keep>)\d+(</span> of 99)", rf"\g<1>{n}\g<2>", s, count=1)
    assert found, "the sponsored amount's sentence is gone from index.html"
    if t != s:
        open("index.html", "w").write(t)
    print(f"covered: {n}")


if __name__ == "__main__":
    main()
