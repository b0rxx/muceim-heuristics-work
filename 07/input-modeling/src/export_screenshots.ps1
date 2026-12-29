# Activity 17 (07/input-modeling): export the two sheets of results/observations.xlsx to PDF for the report
# screenshots. The workbook is opened read-only and closed without saving, so the frozen draw never changes.
param(
    [Parameter(Mandatory = $true)][string]$OutDir
)
$ErrorActionPreference = "Stop"
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
try {
    $wb = $excel.Workbooks.Open((Join-Path $OutDir "observations.xlsx"), 0, $true)
    $gen = $wb.Worksheets.Item("Generator")
    $data = $wb.Worksheets.Item("Data")
    $wb.Windows.Item(1).Visible = $true
    $gen.Activate()
    $wb.Windows.Item(1).DisplayFormulas = $true  # formula view prints wider columns: halve them
    $widths = @{ "A:A" = 12; "B:B" = 16; "C:C" = 13; "D:D" = 18 }
    foreach ($k in $widths.Keys) { $col = $gen.Range($k); $col.ColumnWidth = $widths[$k] }
    $gen.ExportAsFixedFormat(0, (Join-Path $OutDir "excel_generator.pdf"))
    $wb.Windows.Item(1).DisplayFormulas = $false
    $data.Activate()
    $data.ExportAsFixedFormat(0, (Join-Path $OutDir "excel_data.pdf"))
    $wb.Close($false)
    Write-Output "Exported screenshots to $OutDir"
}
finally {
    $excel.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
