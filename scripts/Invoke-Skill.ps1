<#
.SYNOPSIS
PowerShell runner for standalone skill repository gro-server-side-tracking-gtm-capi.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/gro-server-side-tracking-gtm-capi'
)

$ErrorActionPreference = 'Stop'
$SkillId = '333'
$SkillSlug = 'gro-server-side-tracking-gtm-capi'
$RepoUrl = 'https://github.com/vbc-official/gro-server-side-tracking-gtm-capi.git'

$RequiredInputs = @(
    @{ Field = 'Current Tagging Stack'; Detail = 'Web GTM container, CMS/ecommerce platform (Shopify, WooCommerce, custom), and Consent Management Platform (CMP).' },
    @{ Field = 'Server Hosting Target'; Detail = 'Preferred sGTM hosting (Google Cloud Run, Stape, AWS, Cloudflare) and custom subdomain (e.g., metrics.domain.com).' },
    @{ Field = 'Priority Conversion Events'; Detail = 'Standard events to track (PageView, ViewContent, AddToCart, InitiateCheckout, Purchase, Lead).' },
    @{ Field = 'Ad Platform Credentials'; Detail = 'Meta Pixel ID + CAPI Access Token, Google Ads Conversion ID/Label, TikTok Pixel + Events API token.' }
)
$Checklist = @(
    'sGTM architecture diagram with first-party subdomain DNS configuration.',
    'DataLayer schema specifying event_name, event_id, and user_data fields.',
    'Deduplication test screenshot/log from Meta Events Manager and Google Tag Assistant.',
    'Post-launch reconciliation report comparing backend orders vs. Pixel/CAPI counts.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Server-Side GTM and Conversions API Event Deduplication'
            Category = 'Growth, Paid Ads & CRO'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
