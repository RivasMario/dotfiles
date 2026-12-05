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

            # Print Chinese Crab banner
            $R = "${esc}[38;2;255;75;65m"
            $G = "${esc}[38;2;255;215;0m"
            $C = "${esc}[38;2;255;235;205m"
            $B = "${esc}[1m"
            $Z = "${esc}[0m"

            $banner = @"
${R}${B}        /\            /\         ${G}╔══════════════════════════════════════╗
${R}${B}       ( /   @ @    \ )          ${G}║  ${R}🦀  大闸蟹 · VENICE AI ROUTER      ${G}║
${R}${B}        \  __| |__  /            ${G}║  ${C}Model: ${G}venice/qwen-4-35b-a3b        ${G}║
${R}${B}       -/  /"   "\  \-           ${G}║  ${C}Mode:  ${R}Isolated (claude = Anthropic) ${G}║
${R}${B}      /-|  \_____/  |-\          ${G}╚══════════════════════════════════════╝
${R}${B}        \___/   \___/${Z}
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
