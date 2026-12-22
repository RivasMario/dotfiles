# Song Celadon & Imperial Jade (青瓷翡翠) theme for `ccr code` (DeepInfra)
function ccr {
    $realCcr = (Get-Command ccr -CommandType Application,ExternalScript -ErrorAction SilentlyContinue | Select-Object -First 1).Source
    if (-not $realCcr) {
        Write-Error "ccr executable not found on PATH. Install with: npm install -g @musistudio/claude-code-router"
        return
    }

    if ($args.Count -ge 1 -and $args[0] -ieq "code") {
        $esc = [char]27
        $bel = [char]7
        $origTitle = $Host.UI.RawUI.WindowTitle

        try {
            # Switch terminal palette to Song Celadon & Imperial Jade (中国传统色 · 青瓷翡翠)
            [Console]::Write("${esc}]11;#071714${bel}")  # Background: deep pine-jade (黛绿墨)
            [Console]::Write("${esc}]10;#edf5f0${bel}")  # Foreground: mutton-fat jade (羊脂白)
            [Console]::Write("${esc}]12;#d4af37${bel}")  # Cursor: forbidden palace gold (金辉)
            [Console]::Write("${esc}]4;1;#e05a47${bel}") # ANSI red: cinnabar seal (朱砂)
            [Console]::Write("${esc}]4;2;#2ec27e${bel}") # ANSI green: imperial jade (翡翠)
            [Console]::Write("${esc}]4;3;#d4af37${bel}") # ANSI yellow: palace gold (金辉)
            [Console]::Write("${esc}]4;4;#5ca4a9${bel}") # ANSI blue: powder celadon (石青瓷)
            [Console]::Write("${esc}]4;5;#c98bb9${bel}") # ANSI magenta: song plum (藕荷)
            [Console]::Write("${esc}]4;6;#8fd3b8${bel}") # ANSI cyan: longquan celadon (青瓷)
            [Console]::Write("${esc}]0;🐉 青瓷 · DEEPINFRA (DeepSeek)${bel}")

            # Print Song Celadon Porcelain Seal banner + Model Tier Cheat-Sheet
            $CL = "${esc}[38;2;143;211;184m" # Longquan Celadon
            $JD = "${esc}[38;2;46;194;126m"  # Imperial Jade
            $GD = "${esc}[38;2;212;175;55m"  # Palace Gold
            $CN = "${esc}[38;2;224;90;71m"   # Cinnabar Seal
            $WH = "${esc}[38;2;237;245;240m" # Mutton-Fat Jade
            $BG_SEAL = "${esc}[48;2;180;42;34m"
            $D  = "${esc}[2m"
            $B  = "${esc}[1m"
            $Z  = "${esc}[0m"

            $banner = @"
${CL}${B}         ╭──────╮        ${GD}╔══════════════════════════════════════════════╗
${CL}${B}        ╭╯ ${GD}青瓷${CL} ╰╮       ${GD}║ ${BG_SEAL}${WH}${B} 印 ${Z} ${CL}${B}青瓷翡翠 · DEEPINFRA ROUTER           ${GD}║
${CL}${B}        │  ${JD}╭──╮${CL}  │       ${GD}║ ${WH}Default/Sonnet: ${JD}${B}DeepSeek-V4.1-Flash-1214${Z}    ${GD}║
${CL}${B}        ╰╮ ${JD}╰──╯${CL} ╭╯       ${GD}║ ${WH}Opus: ${CN}${B}DeepSeek-V4-Pro${Z}  ${WH}Haiku: ${JD}V4.1-Flash${Z}   ${GD}║
${CL}${B}         ╰──────╯        ${GD}╚══════════════════════════════════════════════╝${Z}
  ${D}/model cheat-sheet:${Z}
  ${CL}LOW ${Z} │ ${WH}DeepSeek-V4.1-Flash-1214${Z}       ${D}(`$0.098/`$0.294)${Z} · Haiku: fast grep, scripts, logs
  ${CL}LOW ${Z} │ ${WH}GLM-5.3-Flash${Z}                  ${D}(`$0.15/`$0.50)${Z} · Steady agentic tool loops
  ${JD}MID ${Z} │ ${JD}${B}DeepSeek-V4.1-Flash-1214${Z}       ${D}(`$0.098/`$0.294)${Z} · ${JD}DEFAULT${Z} · Decomp, C/asm, daily RE
  ${CN}HIGH${Z} │ ${CN}${B}DeepSeek-V4-Pro-0813${Z}           ${D}(`$1.30/`$2.60)${Z} · ${CN}OPUS${Z} · Only when stuck
  ${GD}ALT ${Z} │ ${WH}Kimi-K3.1-Pro${Z}                  ${D}(`$1.90/`$9.50)${Z} · Manual only (watch ctx!)
"@
            Write-Host ""
            Write-Host $banner
            Write-Host ""

            # Guard: prevent a previous `/model opus` from sticking across sessions
            $ccrSettings = Join-Path $env:APPDATA "claude-code-router\profiles\default-claude-code\claude\settings.json"
            if (Test-Path $ccrSettings) {
                $content = Get-Content $ccrSettings -Raw
                if ($content -match '(?m)^(\s*"model"\s*:\s*")([^"]+)(")') {
                    $oldModel = $Matches[2]
                    if ($oldModel -ne "sonnet") {
                        $updated = [regex]::Replace($content, '(?m)^(\s*"model"\s*:\s*")[^"]+(")', '${1}sonnet${2}', 1)
                        Set-Content -Path $ccrSettings -Value $updated -NoNewline -Encoding UTF8
                        Write-Host "  ${GD}↺ Reset persisted /model from '$oldModel' back to 'sonnet' (DeepSeek-V4.1-Flash-1214)${Z}"
                        Write-Host ""
                    }
                }
            }

            & $realCcr @args
        }
        finally {
            # Restore original terminal colors & title cleanly on exit
            [Console]::Write("${esc}]111${bel}")
            [Console]::Write("${esc}]110${bel}")
            [Console]::Write("${esc}]112${bel}")
            [Console]::Write("${esc}]104${bel}")
            [Console]::Write("${esc}]0;${origTitle}${bel}")
        }
    }
    else {
        & $realCcr @args
    }
}
