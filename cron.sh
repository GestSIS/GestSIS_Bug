#!/usr/bin/env bash
# Nettoyage quotidien de Bugsink (lancé par cron, installé par le workflow de déploiement).
# Sans Snappea, rien ne nettoie automatiquement : chunks des sourcemaps (> 1 jour), fichiers non consultés
# depuis 90 jours, fichiers d'ingestion (> 7 jours), tags orphelins et issues déjà marquées pour suppression.
# Les anciens événements ne sont pas touchés tant que MAX_EVENT_AGE_DAYS n'est pas configuré.
set -euo pipefail

cd "$HOME/apps/bugsink.gestsis.ch"
source "$HOME/virtualenv/apps/bugsink.gestsis.ch/3.13/bin/activate"

echo "== $(date -u '+%Y-%m-%d %H:%M:%S') UTC"
bugsink-manage vacuum
