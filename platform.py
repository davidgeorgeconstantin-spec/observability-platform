import time
import logging
from dataclasses import dataclass, field
from typing import Dict, List, Callable
from enum import Enum
from collections import defaultdict

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)

class Severity(Enum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"

@dataclass
class Alert:
    name: str
    severity: Severity
    message: str
    value: float

class MetricsRegistry:
    def __init__(self):
        self.counters: Dict[str, int] = defaultdict(int)
        self.gauges: Dict[str, float] = {}

    def inc(self, name: str, value: int = 1) -> None:
        self.counters[name] += value

    def set_gauge(self, name: str, value: float) -> None:
        self.gauges[name] = value

    def get(self, name: str) -> float:
        return self.gauges.get(name, self.counters.get(name, 0))

class AlertEngine:
    def __init__(self):
        self.rules: List[tuple] = []
        self.fired: List[Alert] = []

    def add_rule(self, metric: str, threshold: float, severity: Severity, message: str):
        self.rules.append((metric, threshold, severity, message))

    def evaluate(self, registry: MetricsRegistry) -> List[Alert]:
        new_alerts = []
        for metric, threshold, severity, message in self.rules:
            value = registry.get(metric)
            if value > threshold:
                alert = Alert(name=metric, severity=severity, message=message, value=value)
                new_alerts.append(alert)
                self.fired.append(alert)
                logger.warning(f"ALERT [{severity.value.upper()}] {message} (value={value})")
        return new_alerts

class ObservabilityPlatform:
    def __init__(self):
        self.metrics = MetricsRegistry()
        self.alerts = AlertEngine()

    def instrument(self):
        self.alerts.add_rule("error_rate", 5.0, Severity.CRITICAL, "Error rate exceeded threshold")
        self.alerts.add_rule("latency_p99", 500.0, Severity.WARNING, "P99 latency too high")
        self.alerts.add_rule("queue_depth", 100.0, Severity.WARNING, "Queue depth growing")

    def simulate(self):
        print("=== Observability Platform ===\n")
        for i in range(20):
            self.metrics.inc("requests_total")
            if i % 7 == 0:
                self.metrics.inc("errors_total")
            error_rate = (self.metrics.get("errors_total") / max(self.metrics.get("requests_total"), 1)) * 100
            self.metrics.set_gauge("error_rate", round(error_rate, 2))
            self.metrics.set_gauge("latency_p99", 200 + i * 20)
            self.metrics.set_gauge("queue_depth", i * 8)
            self.alerts.evaluate(self.metrics)
            time.sleep(0.05)

        print(f"\nTotal alerts fired: {len(self.alerts.fired)}")
        print(f"Final error rate: {self.metrics.get('error_rate')}%")

if __name__ == "__main__":
    platform = ObservabilityPlatform()
    platform.instrument()
    platform.simulate()
