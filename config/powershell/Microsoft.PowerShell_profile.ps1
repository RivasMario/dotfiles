# Custom Chinese Crab + Imperial Red & Gold theme for `ccr code` (Venice AI)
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
            # Switch terminal palette to Imperial Lacquer Red & Gold (Windows Terminal OSC)
            [Console]::Write("${esc}]11;#190707${bel}")  # Background: deep lacquer crimson
            [Console]::Write("${esc}]10;#fff2dc${bel}")  # Foreground: warm ivory
            [Console]::Write("${esc}]12;#ffd700${bel}")  # Cursor: imperial gold
            [Console]::Write("${esc}]4;1;#ff4d4d${bel}") # ANSI red: bright vermilion
            [Console]::Write("${esc}]4;2;#3ddc97${bel}") # ANSI green: jade
            [Console]::Write("${esc}]4;3;#ffd700${bel}") # ANSI yellow: gold
            [Console]::Write("${esc}]4;4;#ff8c42${bel}") # ANSI blue -> warm lantern orange
            [Console]::Write("${esc}]4;5;#ff5e7e${bel}") # ANSI magenta: lotus pink
            [Console]::Write("${esc}]4;6;#f4c430${bel}") # ANSI cyan -> saffron gold
            [Console]::Write("${esc}]0;🦀 大闸蟹 VENICE · Claude Code${bel}")

            # Print Chinese Crab banner + Model Tier Cheat-Sheet
            $R = "${esc}[38;2;255;75;65m"
            $G = "${esc}[38;2;255;215;0m"
            $J = "${esc}[38;2;61;220;151m"
            $C = "${esc}[38;2;255;235;205m"
            $D = "${esc}[2m"
            $B = "${esc}[1m"
            $Z = "${esc}[0m"

            $banner = @"
${R}${B}        /\            /\         ${G}╔══════════════════════════════════════════════╗
${R}${B}       ( /   @ @    \ )          ${G}║  ${R}🦀  大闸蟹 · VENICE AI ROUTER              ${G}║
${R}${B}        \  __| |__  /            ${G}║  ${C}Default/Sonnet: ${G}deepseek-v4-1-flash-uncens  ${G}║
${R}${B}       -/  /"   "\  \-           ${G}║  ${C}Opus: ${R}deepseek-v4-pro  ${C}Haiku: ${J}qwen-4-35b   ${G}║
${R}${B}      /-|  \_____/  |-\          ${G}╚══════════════════════════════════════════════╝
${R}${B}        \___/   \___/${Z}
  ${D}/model cheat-sheet:${Z}
  ${J}LOW ${Z} │ ${C}qwen-4-35b-a3b${Z}                 ${D}(`$0.04/`$0.30)${Z} · Haiku: fast grep, scripts, logs
  ${J}LOW ${Z} │ ${C}glm-5-3-flash-uncensored${Z}       ${D}(`$0.17/`$0.55)${Z} · Steady agentic tool loops
  ${G}MID ${Z} │ ${G}${B}deepseek-v4-1-flash-uncensored${Z} ${D}(`$0.33/`$1.32)${Z} · ${G}DEFAULT${Z} · Decomp, C/asm, daily RE
  ${R}HIGH${Z} │ ${R}${B}deepseek-v4-pro${Z}                ${D}(`$1.65/`$3.30)${Z} · ${R}OPUS${Z} · Hard RE, crypto, structs
  ${R}HIGH${Z} │ ${C}kimi-k3-1-pro${Z}                  ${D}(`$2.00/`$10.0)${Z} · Max reasoning (closest to Opus)
"@
            Write-Host ""
            Write-Host $banner
            Write-Host ""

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
