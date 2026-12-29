#!/bin/sh
# Uruchamia instalator BMW CarPlay na Macu.
# Program nie ma płatnego podpisu Apple, więc Mac blokuje go po pobraniu. Ten plik zdejmuje blokadę tylko z niego.
cd "$(dirname "$0")" || exit 1
xattr -d com.apple.quarantine BMW-CarPlay 2>/dev/null
chmod +x BMW-CarPlay
exec ./BMW-CarPlay
