#!/usr/bin/env bash
# Buduje, podpisuje, notaryzuje w Apple i (opcjonalnie) wypycha paczki BMW CarPlay na Maca (M1+ i Intel).
# Użycie na Macu:
#   ./instalator-komputer/wydaj-mac.sh
# Opcje:
#   --profil NAZWA   użyj podanego profilu z xcrun notarytool
#   --bez-pull       nie uruchamiaj git pull przed budowaniem
#   --bez-push       tylko zbuduj i podpisz lokalnie, bez commita i pusha
set -euo pipefail

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Ten skrypt trzeba uruchomić na Macu (macOS)." >&2
  exit 1
fi

for narzedzie in python3 dotnet codesign xcrun ditto security git; do
  if ! command -v "$narzedzie" >/dev/null 2>&1; then
    echo "Brakuje narzędzia: $narzedzie" >&2
    exit 1
  fi
done

TU="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$TU/.." && pwd)"
PLIK_PROFILU="$HOME/.bmw-carplay-notary-profil"
PROFIL="${NOTARY_PROFIL:-}"
ROBIC_PULL=1
ROBIC_PUSH=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profil) PROFIL="${2:?Podaj nazwę profilu po --profil}"; shift 2 ;;
    --bez-pull) ROBIC_PULL=0; shift ;;
    --bez-push) ROBIC_PUSH=0; shift ;;
    -h|--help)
      sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
      exit 0
      ;;
    *) echo "Nieznana opcja: $1" >&2; exit 1 ;;
  esac
done

# 1. Aktualizacja repozytorium (jeśli jesteśmy na main i nie ma niezapisanych zmian)
if [[ "$ROBIC_PULL" -eq 1 ]]; then
  GALAZ="$(git -C "$REPO" rev-parse --abbrev-ref HEAD)"
  if [[ "$GALAZ" == "main" && -z "$(git -C "$REPO" status --porcelain)" ]]; then
    echo "==> Pobieram najnowsze zmiany z GitHuba (git pull)..."
    git -C "$REPO" pull --ff-only origin main
  else
    echo "==> Pomijam git pull (gałąź: $GALAZ lub są lokalne zmiany)."
  fi
fi

# 2. Znalezienie paczek CIC i NBT
CIC_ZIP="$REPO/CIC-High/CIC-Play-pendrive.zip"
[[ -f "$CIC_ZIP" ]] || { echo "Nie znaleziono paczki CIC: $CIC_ZIP" >&2; exit 1; }

NBT_ZIPS=("$REPO"/NBT/NBT-Play-*.zip)
if [[ ${#NBT_ZIPS[@]} -ne 1 || ! -f "${NBT_ZIPS[0]}" ]]; then
  echo "Oczekiwano dokładnie jednej paczki NBT/NBT-Play-*.zip." >&2
  exit 1
fi
NBT_ZIP="${NBT_ZIPS[0]}"

# 3. Wykrycie certyfikatu Developer ID Application w pęku kluczy
if [[ -z "${CERT:-}" ]]; then
  LISTA_CERT="$(security find-identity -v -p codesigning)"
  CERT="$(printf '%s\n' "$LISTA_CERT" | sed -n 's/.*"\(Developer ID Application:.*5G2JJGKDVY.*\)".*/\1/p' | head -n 1)"
  if [[ -z "$CERT" ]]; then
    CERT="$(printf '%s\n' "$LISTA_CERT" | sed -n 's/.*"\(Developer ID Application:.*\)".*/\1/p' | head -n 1)"
  fi
fi
if [[ -z "${CERT:-}" ]]; then
  echo "Nie znaleziono certyfikatu 'Developer ID Application' w pęku kluczy." >&2
  security find-identity -v -p codesigning >&2 || true
  exit 1
fi
echo "==> Certyfikat: $CERT"

# 4. Profil do notaryzacji Apple (xcrun notarytool)
if [[ -z "$PROFIL" && -f "$PLIK_PROFILU" ]]; then
  PROFIL="$(head -n 1 "$PLIK_PROFILU" | tr -d '\r\n')"
fi
if [[ -z "$PROFIL" ]]; then
  echo ""
  echo "Potrzebny jest profil notarytool (Apple) do sprawdzenia programu."
  echo "Jeśli już go kiedyś zapisałeś, wpisz jego nazwę."
  echo "Jeśli nie pamiętasz albo robisz to pierwszy raz, wpisz: nowy"
  read -rp "Nazwa profilu notarytool [nowy]: " PROFIL
  PROFIL="${PROFIL:-nowy}"
  if [[ "$PROFIL" == "nowy" ]]; then
    PROFIL="bmw-carplay-notary"
    read -rp "Apple ID (e-mail): " APPLE_ID
    read -rp "Team ID [5G2JJGKDVY]: " TEAM_ID
    TEAM_ID="${TEAM_ID:-5G2JJGKDVY}"
    read -rsp "Hasło do aplikacji (App-Specific Password z account.apple.com): " APP_PASS
    echo ""
    xcrun notarytool store-credentials "$PROFIL" \
      --apple-id "$APPLE_ID" \
      --team-id "$TEAM_ID" \
      --password "$APP_PASS"
  fi
  printf '%s\n' "$PROFIL" > "$PLIK_PROFILU"
fi
echo "==> Profil notarytool: $PROFIL"

# 5. Budowanie obu wersji na Maca (bez lokalnych kluczy prywatnych)
TMP="$(mktemp -d /tmp/bmw-mac.XXXXXX)"
trap 'rm -rf "$TMP"' EXIT

echo "==> Buduję BMW CarPlay na Mac M1+ (osx-arm64) i Mac Intel (osx-x64)..."
python3 "$TU/buduj.py" "$CIC_ZIP" "$NBT_ZIP" "$TMP" --system osx-arm64 osx-x64 --bez-kluczy

cat > "$TMP/ent.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>com.apple.security.cs.allow-jit</key><true/>
</dict></plist>
EOF

# 6. Podpis, notaryzacja Apple, stapler i spakowanie do gotowe/
for NAZWA in BMW-CarPlay-Mac-M1-i-nowsze BMW-CarPlay-Mac-Intel; do
  APP="$TMP/$NAZWA/BMW CarPlay.app"
  echo ""
  echo "==> Podpisuję: $NAZWA"
  codesign --force --options runtime --timestamp --entitlements "$TMP/ent.plist" --sign "$CERT" "$APP"
  codesign --verify --deep --strict -v "$APP"

  echo "==> Wysyłam do notaryzacji Apple: $NAZWA (to trwa zwykle 1–3 minuty)..."
  ditto -c -k --keepParent "$APP" "$TMP/$NAZWA-apple.zip"
  xcrun notarytool submit "$TMP/$NAZWA-apple.zip" --keychain-profile "$PROFIL" --wait

  echo "==> Przypinam bilet Apple i pakuję do gotowe/$NAZWA.zip..."
  xcrun stapler staple "$APP"
  xcrun stapler validate "$APP"
  spctl --assess --type execute -vv "$APP"

  rm -f "$TU/gotowe/$NAZWA.zip"
  ditto -c -k --keepParent "$TMP/$NAZWA" "$TU/gotowe/$NAZWA.zip"
done

# 7. Próba uruchomienia gotowej paczki na tym Macu
if [[ "$(uname -m)" == "arm64" ]]; then
  PACZKA_TEST="$TU/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip"
else
  PACZKA_TEST="$TU/gotowe/BMW-CarPlay-Mac-Intel.zip"
fi
echo ""
echo "==> Sprawdzam gotową paczkę: $(basename "$PACZKA_TEST")..."
mkdir -p "$TMP/test"
(cd "$TMP/test" && python3 "$TU/test/uruchom.py" "$PACZKA_TEST")

echo ""
echo "==> Gotowe paczki w $TU/gotowe/:"
ls -lh "$TU/gotowe/BMW-CarPlay-Mac-"*.zip

# 8. Commit i push na GitHuba
if [[ "$ROBIC_PUSH" -eq 1 ]]; then
  echo ""
  read -rp "Wypchnąć oba pliki na GitHuba (git commit + push)? [T/n] " ODP
  if [[ -z "$ODP" || "$ODP" =~ ^[TtYy]$ ]]; then
    git -C "$REPO" add instalator-komputer/gotowe/BMW-CarPlay-Mac-M1-i-nowsze.zip instalator-komputer/gotowe/BMW-CarPlay-Mac-Intel.zip
    if git -C "$REPO" diff --cached --quiet; then
      echo "Brak zmian do wysłania."
    else
      git -C "$REPO" commit -m "Instalator na Maca: nowe podpisane paczki"
      git -C "$REPO" push origin HEAD
      echo "==> Wysłano na GitHuba!"
    fi
  else
    echo "Pominięto push. Paczki czekają w instalator-komputer/gotowe/."
  fi
fi
