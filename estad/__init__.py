"""Resolvedor de Estadística Aplicada según el apunte del Ing. Sergio Dopazo.

Módulos: media (I), varianza (II), bernoulli (III), comp_varianzas (IV), comp_medias (V),
chi2 (VI), regresion (VII y VIII). Cada función devuelve un Resultado con valores, decisión y pasos.
"""
from . import bernoulli, chi2, comp_medias, comp_varianzas, media, regresion, varianza
from .core import Resultado

__all__ = ["media", "varianza", "bernoulli", "comp_varianzas", "comp_medias", "chi2", "regresion", "Resultado"]
