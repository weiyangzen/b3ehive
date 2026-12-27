#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

SKILLS=(
  compete-cron-builder
  execution-cron-builder
  learn-cron-builder
  optimization-cron-builder
  looper-cron-builder
  b3e-math-macro
  b3e-math-micro
)

DEPRECATED_SKILLS=(
  debate-cron-builder
  debating-cron-builder
  research-cron-builder
  migration-cron-builder
)

usage() {
  cat <<'USAGE'
Usage: scripts/install_skills.sh [--target codex|cursor|grok|opencode|openclaw|hermes|antigravity|agy|pi|omp|both|all] [--scope user|project] [--project-dir PATH] [--link] [--dry-run]

Installs b3ehive's five core portable SKILL.md directories plus two bundled b3e-math companion skills (b3e-math-macro, b3e-math-micro) for Codex, Cursor, Grok Build, opencode, OpenClaw, Hermes, Antigravity, Pi, OMP, or all supported targets.


--link symlinks each skill to this checkout so updates arrive with `git pull`.
Copies carry a .b3ehive-version stamp that `bin/b3ehive doctor` checks.

Defaults:
  --target all
  --scope user
  --project-dir .

Install roots:
  Codex user:        ~/.codex/skills
  Cursor user:       ~/.cursor/skills
  Grok Build user:   ~/.grok/skills
  opencode user:     ~/.config/opencode/skills
  OpenClaw user:      ~/.openclaw/skills
  Hermes user:        ~/.hermes/skills
  Antigravity user:   ~/.gemini/config/skills
  Pi user:            ~/.pi/agent/skills
  OMP user:           ~/.omp/agent/skills
  Codex project:     <project-dir>/.codex/skills
  Cursor project:    <project-dir>/.cursor/skills
  Grok project:      <project-dir>/.grok/skills
  opencode project:  <project-dir>/.opencode/skills
  OpenClaw project:   <project-dir>/skills
  Hermes project:     <project-dir>/skills
  Antigravity project: <project-dir>/.agents/skills
  Pi project:         <project-dir>/.pi/skills
  OMP project:        <project-dir>/.omp/skills
USAGE
}

target="all"
scope="user"
project_dir="."
dry_run=0
link=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      target="${2:?missing value for --target}"
      shift 2
      ;;
    --scope)
      scope="${2:?missing value for --scope}"
      shift 2
      ;;
    --project-dir)
      project_dir="${2:?missing value for --project-dir}"
      shift 2
      ;;
    --dry-run)
      dry_run=1
      shift
      ;;
    --link)
      link=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown argument: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

case "$target" in
  codex|cursor|grok|opencode|openclaw|hermes|antigravity|agy|pi|omp|both|all) ;;
  *)
    echo "--target must be codex, cursor, grok, opencode, openclaw, hermes, antigravity (agy), pi, omp, both, all" >&2
    exit 2
    ;;
esac

case "$scope" in
  user|project) ;;
  *)
    echo "--scope must be user or project" >&2
    exit 2
    ;;
esac

VERSION="$(cat "${ROOT_DIR}/VERSION")"

skill_digest() {
  (cd "$1" && find . -type f ! -name .b3ehive-version ! -name .DS_Store -print0 | LC_ALL=C sort -z \
    | xargs -0 shasum -a 256 | shasum -a 256 | cut -c1-16)
}

stamp_skill() {
  local skill="$1" dst="$2"
  printf 'version=%s\nskill=%s\ndigest=%s\n' "$VERSION" "$skill" "$(skill_digest "${ROOT_DIR}/${skill}")" \
    > "${dst}/.b3ehive-version"
}

install_root() {
  local platform="$1"
  if [[ "$scope" == "user" ]]; then
    case "$platform" in
      codex) printf '%s\n' "${HOME}/.codex/skills" ;;
      cursor) printf '%s\n' "${HOME}/.cursor/skills" ;;
      grok) printf '%s\n' "${GROK_SKILLS_HOME:-${HOME}/.grok/skills}" ;;
      opencode) printf '%s\n' "${XDG_CONFIG_HOME:-${HOME}/.config}/opencode/skills" ;;
      openclaw) printf '%s\n' "${OPENCLAW_SKILLS_HOME:-${HOME}/.openclaw/skills}" ;;
      hermes) printf '%s\n' "${HERMES_SKILLS_HOME:-${HOME}/.hermes/skills}" ;;
      antigravity|agy) printf '%s\n' "${ANTIGRAVITY_SKILLS_HOME:-${HOME}/.gemini/config/skills}" ;;
      pi) printf '%s\n' "${PI_SKILLS_HOME:-${HOME}/.pi/agent/skills}" ;;
      omp) printf '%s\n' "${OMP_SKILLS_HOME:-${HOME}/.omp/agent/skills}" ;;
    esac
  else
    case "$platform" in
      codex) printf '%s\n' "${project_dir}/.codex/skills" ;;
      cursor) printf '%s\n' "${project_dir}/.cursor/skills" ;;
      grok) printf '%s\n' "${project_dir}/.grok/skills" ;;
      opencode) printf '%s\n' "${project_dir}/.opencode/skills" ;;
      openclaw) printf '%s\n' "${project_dir}/skills" ;;
      hermes) printf '%s\n' "${project_dir}/skills" ;;
      antigravity|agy) printf '%s\n' "${project_dir}/.agents/skills" ;;
      pi) printf '%s\n' "${project_dir}/.pi/skills" ;;
      omp) printf '%s\n' "${project_dir}/.omp/skills" ;;
    esac
  fi
}


install_for_platform() {
  local platform="$1"
  local root
  root="$(install_root "$platform")"

  if [[ "$dry_run" -eq 1 ]]; then
    echo "[dry-run] mkdir -p ${root}"
  else
    mkdir -p "$root"
  fi

  for skill in "${DEPRECATED_SKILLS[@]}"; do
    local dst="${root}/${skill}"
    if [[ "$dry_run" -eq 1 ]]; then
      echo "[dry-run] remove deprecated ${dst}"
    else
      rm -rf "$dst"
      echo "Removed deprecated ${platform}: ${dst}"
    fi
  done

  for skill in "${SKILLS[@]}"; do
    local src="${ROOT_DIR}/${skill}"
    local dst="${root}/${skill}"
    if [[ ! -f "${src}/SKILL.md" ]]; then
      echo "Missing skill source: ${src}/SKILL.md" >&2
      exit 1
    fi
    if [[ "$dry_run" -eq 1 ]]; then
      echo "[dry-run] install ${src} -> ${dst} (link=${link})"
    elif [[ "$link" -eq 1 ]]; then
      rm -rf "$dst"
      ln -s "$src" "$dst"
      echo "Linked ${platform}: ${dst} -> ${src}"
    else
      rm -rf "$dst"
      cp -a "$src" "$dst"
      stamp_skill "$skill" "$dst"
      echo "Installed ${platform}: ${dst} (${VERSION})"
    fi
  done
}

platforms=()
case "$target" in
  codex) platforms=(codex) ;;
  cursor) platforms=(cursor) ;;
  grok) platforms=(grok) ;;
  opencode) platforms=(opencode) ;;
  openclaw) platforms=(openclaw) ;;
  hermes) platforms=(hermes) ;;
  antigravity|agy) platforms=(antigravity) ;;
  pi) platforms=(pi) ;;
  omp) platforms=(omp) ;;
  both) platforms=(codex) ;;
  all) platforms=(codex cursor grok opencode openclaw hermes antigravity pi omp) ;;
esac

installed_roots=":"
for platform in "${platforms[@]}"; do
  root="$(install_root "$platform")"
  case "$installed_roots" in
    *":${root}:"*)
      echo "Skipping ${platform}: install root already handled (${root})"
      ;;
    *)
      install_for_platform "$platform"
      installed_roots="${installed_roots}${root}:"
      ;;
  esac
done
