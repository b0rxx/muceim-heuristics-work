# Activity 17 (07/input-modeling): generate 50 random observations of three distributions IN EXCEL (COM automation).
# Sheet "Generator" holds the parameters and the RAND()-based formulas; sheet "Data" freezes one draw as values
# (RAND() is volatile, so the frozen copy is what Python fits). Screenshots: export_screenshots.ps1 (read-only).
param(
    [Parameter(Mandatory = $true)][string]$OutDir
)
$ErrorActionPreference = "Stop"
$xlsx = Join-Path $OutDir "observations.xlsx"
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false
try {
    $wb = $excel.Workbooks.Add()
    while ($wb.Worksheets.Count -lt 2) { [void]$wb.Worksheets.Add() }
    $gen = $wb.Worksheets.Item(1); $gen.Name = "Generator"
    $data = $wb.Worksheets.Item(2); $data.Name = "Data"

    # Fetch the Range object first and then set the property (PowerShell's COM binder is unreliable otherwise).
    function Set-Cell($ws, [string]$address, [string]$text) { $cell = $ws.Range($address); $cell.Formula = $text }

    Set-Cell $gen "A1" "Input modeling (Excel RAND)"
    $labels = @("Normal mean", "Normal std. dev.", "Exponential mean", "Lognormal mu (log scale)", "Lognormal sigma (log scale)")
    $values = @("50", "10", "4", "2", "0.5")
    for ($i = 0; $i -lt 5; $i++) {
        Set-Cell $gen ("A" + (3 + $i)) $labels[$i]
        Set-Cell $gen ("B" + (3 + $i)) $values[$i]
    }
    $headers = @("Obs", "Normal", "Exponential", "Lognormal")
    $cols = @("A", "B", "C", "D")
    for ($c = 0; $c -lt 4; $c++) { Set-Cell $gen ($cols[$c] + "9") $headers[$c]; Set-Cell $data ($cols[$c] + "9") $headers[$c] }
    Set-Cell $gen "A10:A59" '=ROW()-9'
    Set-Cell $gen "B10:B59" '=NORM.INV(RAND(),$B$3,$B$4)'
    Set-Cell $gen "C10:C59" '=-$B$5*LN(1-RAND())'
    Set-Cell $gen "D10:D59" '=LOGNORM.INV(RAND(),$B$6,$B$7)'
    $excel.CalculateFull()

    # Freeze one realization with Copy + Paste Special (values), plus summary statistics computed by Excel.
    Set-Cell $data "A1" "Frozen draw (values) for Python"
    $source = $gen.Range("A10:D59"); [void]$source.Copy()
    $target = $data.Range("A10"); [void]$target.PasteSpecial(-4163)
    $stats = @(@("Mean", "AVERAGE"), @("Std. dev.", "STDEV.S"), @("Minimum", "MIN"), @("Maximum", "MAX"), @("Skewness", "SKEW"))
    for ($i = 0; $i -lt 5; $i++) {
        Set-Cell $data ("A" + (3 + $i)) $stats[$i][0]
        foreach ($col in @("B", "C", "D")) {
            Set-Cell $data ($col + (3 + $i)) ("=" + $stats[$i][1] + "(" + $col + "10:" + $col + "59)")
        }
    }
    Set-Cell $data "B2" "Normal"; Set-Cell $data "C2" "Exponential"; Set-Cell $data "D2" "Lognormal"
    foreach ($ws in @($gen, $data)) {
        $ws.Range("A1").Font.Bold = $true
        $ws.Range("A9:D9").Font.Bold = $true
        $ws.Range("A:A").ColumnWidth = 25
        $ws.Range("B:B").ColumnWidth = 33
        $ws.Range("C:C").ColumnWidth = 27
        $ws.Range("D:D").ColumnWidth = 36
        $ws.Range("B10:D59").NumberFormatLocal = "0,0000"  # local format: this Excel uses the Spanish locale (decimal comma)
        $ws.PageSetup.PrintGridlines = $true
        $ws.PageSetup.PrintHeadings = $true
        $ws.PageSetup.PrintArea = "A1:D24"
        $ws.PageSetup.Zoom = $false
        $ws.PageSetup.FitToPagesWide = 1
        $ws.PageSetup.FitToPagesTall = 1
    }
    $gen.Range("B3:B7").Interior.Color = 10086143  # light yellow inputs, as in the course spreadsheets
    $data.Range("B3:D7").NumberFormatLocal = "0,0000"
    $excel.CalculateFull()
    $wb.SaveAs($xlsx, 51)

    $wb.Close($false)
    Write-Output "Saved $xlsx"
}
finally {
    $excel.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
