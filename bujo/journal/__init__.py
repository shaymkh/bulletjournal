"""Package gerant l'organisation du journal en logs."""

from bujo.journal.journal import Journal
from bujo.journal.log import Log
from bujo.journal.log_mensuel import LogMensuel
from bujo.journal.log_quotidien import LogQuotidien

__all__ = ["Journal", "Log", "LogMensuel", "LogQuotidien"]
