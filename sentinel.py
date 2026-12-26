"""Deterministic diagnostic core for Bittensor response test fixtures.
No network calls, staking or real validator registration."""
from dataclasses import dataclass
from math import isfinite
from statistics import median
@dataclass(frozen=True)
class Observation:
    uid:int
    latency_ms:float
    status:str
    payload_valid:bool
@dataclass(frozen=True)
class Report:
    total:int
    healthy:int
    timeouts:int
    invalid:int
    other_errors:int
    median_healthy_ms:float|None
    failing_uids:tuple[int,...]
def diagnose(observations:list[Observation],timeout_ms:float=2000)->Report:
    if not isfinite(timeout_ms) or timeout_ms<=0: raise ValueError("timeout must be positive")
    good=[]; failures=set(); timed=invalid=other=0
    for o in observations:
        if type(o.uid) is not int or o.uid<0 or not isfinite(o.latency_ms) or o.latency_ms<0: raise ValueError("invalid observation")
        if o.status=="timeout" or o.latency_ms>timeout_ms: timed+=1
        elif o.status!="ok": other+=1
        elif not o.payload_valid: invalid+=1
        else:
            good.append(o.latency_ms);continue
        failures.add(o.uid)
    return Report(len(observations),len(good),timed,invalid,other,median(good) if good else None,tuple(sorted(failures)))
