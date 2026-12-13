# generate-recipes-json.ps1

$ErrorActionPreference = "Continue"

$WebsiteRoot = Split-Path $PSScriptRoot -Parent
$OutputFile = Join-Path $WebsiteRoot "recipes.json"

Write-Host "Website Root : $WebsiteRoot"
Write-Host "Output File  : $OutputFile"

$recipes = @()

$htmlFiles = Get-ChildItem `
    -Path $WebsiteRoot `
    -Recurse `
    -Filter "*.html"

foreach ($file in $htmlFiles)
{
    if ($file.Name -eq "index.html")
    {
        continue
    }

    Write-Host "Processing $($file.Name)..."

    try
    {
        $html = Get-Content $file.FullName -Raw -Encoding UTF8

        $jsonLdBlocks = [regex]::Matches(
    $html,
    '(?:<script|&lt;script)[^>]*type\s*=\s*["'']application/ld\+json["''][^>]*(?:>|&gt;)(.*?)(?:</script>|&lt;/script&gt;)',
    [System.Text.RegularExpressions.RegexOptions]::Singleline `
    -bor `
    [System.Text.RegularExpressions.RegexOptions]::IgnoreCase
)

        foreach ($block in $jsonLdBlocks)
        {
            try
            {
                $jsonText = $block.Groups[1].Value.Trim()

                if ([string]::IsNullOrWhiteSpace($jsonText))
                {
                    continue
                }

                $schema = $jsonText | ConvertFrom-Json

                if ($schema.'@type' -ne 'Recipe')
                {
                    continue
                }


$relativePath = $file.FullName.Substring($WebsiteRoot.Length)

$relativePath = $relativePath.TrimStart('\')

$relativePath = $relativePath.Replace('\','/')

                $title = $file.BaseName
                if ($schema.name)
                {
                    $title = [string]$schema.name
                }

                $category = $file.Directory.Name
                if ($schema.recipeCategory)
                {
                    $category = [string]$schema.recipeCategory
                }

                $description = ""
                if ($schema.description)
                {
                    $description = [string]$schema.description
                }

                $keywords = ""
                if ($schema.keywords)
                {
                    if ($schema.keywords -is [array])
                    {
                        $keywords = $schema.keywords -join ", "
                    }
                    else
                    {
                        $keywords = [string]$schema.keywords
                    }
                }

                $image = ""
                if ($schema.image)
                {
                    if ($schema.image -is [array])
                    {
                        $image = [string]$schema.image[0]
                    }
                    else
                    {
                        $image = [string]$schema.image
                    }
                }

                $recipe = [PSCustomObject]@{
                    title       = $title
                    category    = $category
                    description = $description
                    keywords    = $keywords
                    image       = $image
                    path        = $relativePath
                }
                
                $recipes += $recipe

                Write-Host "  Added: $title"
            }
            catch
            {
                Write-Warning "Invalid JSON-LD in $($file.Name)"
            }
        }
    }
    catch
    {
        Write-Warning "Unable to read $($file.FullName)"
    }
}

$recipes |
    Sort-Object title |
    ConvertTo-Json -Depth 10 |
    Set-Content $OutputFile -Encoding UTF8

Write-Host ""
Write-Host "Generated recipes.json"
Write-Host "Recipes found: $($recipes.Count)"