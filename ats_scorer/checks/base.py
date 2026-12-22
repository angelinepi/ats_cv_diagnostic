from ..models import Finding


def finding_if(triggered, check_id, severity, params):
    return (Finding(check_id, severity, params),) if triggered else ()


def thresholds(config):
    return config["weights"]["thresholds"]
