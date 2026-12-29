"""All models, by name. Add a new model here."""
from ml.lab import LAB
from ml.survey import SURVEY

MODELS = {spec.name: spec for spec in (LAB, SURVEY)}
