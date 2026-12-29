# Activity 18 (07/mcs-spreadsheet): rebuild the bookstore Monte Carlo model of slides 32-33 in Excel (COM automation).
# Sheet "Model" reproduces the slide cell by cell (1,000 replicas with RAND() and VLOOKUP); sheet "Compare" evaluates
# five order quantities on the same 1,000 simulated demands (common random numbers) next to the exact expected profit.
# The workbook is calculated once, switched to manual calculation (press F9 in Excel to draw new replicas), saved,
# and exported to PDF in the same session, so the screenshots show exactly the values stored in the file.
param(
    [Parameter(Mandatory = $true)][string]$OutDir
)
$ErrorActionPreference = "Stop"
$xlsx = Join-Path $OutDir "bookstore_mcs.xlsx"
$excel = New-Object -ComObject Excel.Application
$excel.Visible = $false
$excel.DisplayAlerts = $false

# Fetch the Range object first and then set the property (PowerShell's COM binder is unreliable otherwise).
function Set-Cell($ws, [string]$address, [string]$text) { $cell = $ws.Range($address); $cell.Formula = $text }
function Set-Bold($ws, [string]$address) { $cell = $ws.Range($address); $cell.Font.Bold = $true }

try {
    $wb = $excel.Workbooks.Add()
    while ($wb.Worksheets.Count -lt 2) { [void]$wb.Worksheets.Add() }
    $m = $wb.Worksheets.Item(1); $m.Name = "Model"
    $c = $wb.Worksheets.Item(2); $c.Name = "Compare"

    # ---- Inputs (yellow) and decision variable (red), as in slide 32 ----
    Set-Cell $m "A1" "Cost data (Eur)"; Set-Cell $m "A2" "Unit cost"; Set-Cell $m "B2" "7.5"
    Set-Cell $m "A3" "Unit sell price"; Set-Cell $m "B3" "10"
    Set-Cell $m "A4" "Unit refund"; Set-Cell $m "B4" "2.5"
    Set-Cell $m "D1" "Demand distribution"; Set-Cell $m "D2" "Cum. Prob."; Set-Cell $m "E2" "Demand"; Set-Cell $m "F2" "Probability"
    $demand = @("100", "150", "200", "250", "300"); $prob = @("0.3", "0.2", "0.3", "0.15", "0.05")
    for ($i = 0; $i -lt 5; $i++) {
        $r = 3 + $i
        Set-Cell $m ("E" + $r) $demand[$i]; Set-Cell $m ("F" + $r) $prob[$i]
        if ($i -eq 0) { Set-Cell $m "D3" "0" } else { Set-Cell $m ("D" + $r) ("=D" + ($r - 1) + "+F" + ($r - 1)) }
    }
    Set-Cell $m "A8" "Decision variable"; Set-Cell $m "A9" "Order quantity"; Set-Cell $m "B9" "200"

    # ---- Summary measures and 95% confidence interval ----
    Set-Cell $m "A11" "Summary measures for simulation below"
    Set-Cell $m "A12" "Mean profit"; Set-Cell $m "B12" "=AVERAGE(G19:G1018)"
    Set-Cell $m "A13" "StDev of profit"; Set-Cell $m "B13" "=STDEV(G19:G1018)"
    Set-Cell $m "A14" "Min profit"; Set-Cell $m "B14" "=MIN(G19:G1018)"
    Set-Cell $m "A15" "Max profit"; Set-Cell $m "B15" "=MAX(G19:G1018)"
    Set-Cell $m "D12" "95% confidence interval for expected profit"
    Set-Cell $m "D13" "Lower limit"; Set-Cell $m "E13" '=$B$12-1.96*$B$13/SQRT(1000)'
    Set-Cell $m "D14" "Upper limit"; Set-Cell $m "E14" '=$B$12+1.96*$B$13/SQRT(1000)'

    # ---- 1,000 replications (rows 19-1018) ----
    Set-Cell $m "A17" "Simulation"
    $hdr = @("Replication", "Rand", "Demand", "Revenue (Eur)", "Cost (Eur)", "Refund (Eur)", "Profit (Eur)")
    $cols = @("A", "B", "C", "D", "E", "F", "G")
    for ($k = 0; $k -lt 7; $k++) { Set-Cell $m ($cols[$k] + "18") $hdr[$k] }
    Set-Cell $m "A19:A1018" "=ROW()-18"
    Set-Cell $m "B19:B1018" "=RAND()"
    Set-Cell $m "C19:C1018" '=VLOOKUP(B19,$D$3:$F$7,2)'
    Set-Cell $m "D19:D1018" '=$B$3*MIN(C19,$B$9)'
    Set-Cell $m "E19:E1018" '=$B$2*$B$9'
    Set-Cell $m "F19:F1018" '=$B$4*MAX($B$9-C19,0)'
    Set-Cell $m "G19:G1018" '=D19+F19-E19'

    # ---- Compare: five order quantities on the same demands (common random numbers) ----
    Set-Cell $c "A1" "Order quantities evaluated on the same 1,000 demands of sheet Model (common random numbers)"
    Set-Cell $c "A3" "Order quantity"; Set-Cell $c "A4" "Mean profit (simulated)"; Set-Cell $c "A5" "StDev of profit"
    Set-Cell $c "A6" "95% CI lower limit"; Set-Cell $c "A7" "95% CI upper limit"; Set-Cell $c "A8" "Exact expected profit"
    Set-Cell $c "A10" "Replication"; Set-Cell $c "B10" "Demand"
    $qcols = @("C", "D", "E", "F", "G"); $qs = @("100", "150", "200", "250", "300")
    for ($k = 0; $k -lt 5; $k++) {
        $q = $qcols[$k]
        Set-Cell $c ($q + "3") $qs[$k]
        Set-Cell $c ($q + "10") ("=" + $q + "3")
        Set-Cell $c ($q + "4") ("=AVERAGE(" + $q + "11:" + $q + "1010)")
        Set-Cell $c ($q + "5") ("=STDEV(" + $q + "11:" + $q + "1010)")
        Set-Cell $c ($q + "6") ("=" + $q + "4-1.96*" + $q + "5/SQRT(1000)")
        Set-Cell $c ($q + "7") ("=" + $q + "4+1.96*" + $q + "5/SQRT(1000)")
        # E[profit] = sum_d p_d (price min(d,Q) + refund max(Q-d,0)) - cost Q, with min/max written as SUMPRODUCT terms.
        $e = 'Model!$E$3:$E$7'; $p = 'Model!$F$3:$F$7'
        Set-Cell $c ($q + "8") ("=SUMPRODUCT($p,Model!`$B`$3*($e-($e>$q`$3)*($e-$q`$3))+Model!`$B`$4*(($q`$3>$e)*($q`$3-$e)))-Model!`$B`$2*$q`$3")
    }
    Set-Cell $c "A11:A1010" "=ROW()-10"
    Set-Cell $c "B11:B1010" "=Model!C19"
    Set-Cell $c "C11:G1010" '=Model!$B$3*MIN($B11,C$3)+Model!$B$4*MAX(C$3-$B11,0)-Model!$B$2*C$3'

    # ---- Formatting (local number formats: this Excel uses the Spanish locale, decimal comma) ----
    foreach ($a in @("A1", "D1", "A8", "A11", "A17", "A18:G18", "D12")) { Set-Bold $m $a }
    foreach ($a in @("A1", "A3:G3", "A10:G10")) { Set-Bold $c $a }
    $yellow = 10086143; $red = 13421823
    foreach ($a in @("B2:B4", "E3:F7")) { $rg = $m.Range($a); $rg.Interior.Color = $yellow }
    $rg = $m.Range("B9"); $rg.Interior.Color = $red
    $rg = $m.Range("B2:B4"); $rg.NumberFormatLocal = "0,00"
    $rg = $m.Range("D3:D7"); $rg.NumberFormatLocal = "0,00"
    $rg = $m.Range("F3:F7"); $rg.NumberFormatLocal = "0,00"
    $rg = $m.Range("B12:B13"); $rg.NumberFormatLocal = "0,00"
    $rg = $m.Range("E13:E14"); $rg.NumberFormatLocal = "0,00"
    $rg = $m.Range("B19:B1018"); $rg.NumberFormatLocal = "0,000"
    $rg = $m.Range("D19:G1018"); $rg.NumberFormatLocal = "#.##0"
    $rg = $c.Range("C4:G8"); $rg.NumberFormatLocal = "0,00"
    $rg = $c.Range("C11:G1010"); $rg.NumberFormatLocal = "#.##0"
    $widths = @{ "A:A" = 21; "B:B" = 9; "C:C" = 9; "D:D" = 13; "E:E" = 11; "F:F" = 12; "G:G" = 11 }
    foreach ($k in $widths.Keys) { $col = $m.Range($k); $col.ColumnWidth = $widths[$k] }
    $col = $c.Range("A:A"); $col.ColumnWidth = 22
    $col = $c.Range("B:G"); $col.ColumnWidth = 11
    foreach ($ws in @($m, $c)) {
        $ws.PageSetup.PrintGridlines = $true
        $ws.PageSetup.PrintHeadings = $true
        $ws.PageSetup.Zoom = $false
        $ws.PageSetup.FitToPagesWide = 1
        $ws.PageSetup.FitToPagesTall = 1
    }
    $m.PageSetup.PrintArea = "A1:G25"
    $c.PageSetup.PrintArea = "A1:G16"

    $excel.CalculateFull()
    $excel.Calculation = -4135  # xlCalculationManual: the stored values and the screenshots stay identical
    $wb.SaveAs($xlsx, 51)

    $wb.Windows.Item(1).Visible = $true
    $m.Activate()
    $m.ExportAsFixedFormat(0, (Join-Path $OutDir "excel_model_values.pdf"))
    $c.Activate()
    $c.ExportAsFixedFormat(0, (Join-Path $OutDir "excel_compare.pdf"))
    $m.Activate()
    $wb.Windows.Item(1).DisplayFormulas = $true
    $narrow = @{ "A:A" = 14; "B:B" = 10; "C:C" = 15; "D:D" = 14; "E:E" = 14; "F:F" = 15; "G:G" = 9 }  # formula view prints wider
    foreach ($k in $narrow.Keys) { $col = $m.Range($k); $col.ColumnWidth = $narrow[$k] }
    $m.ExportAsFixedFormat(0, (Join-Path $OutDir "excel_model_formulas.pdf"))
    $wb.Close($false)
    Write-Output "Saved $xlsx"
}
finally {
    $excel.Quit()
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)
}
