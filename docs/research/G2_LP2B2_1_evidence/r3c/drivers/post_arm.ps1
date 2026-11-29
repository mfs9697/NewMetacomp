param([Parameter(Mandatory=$true)][string]$Arm)
# LP2-B2.1-WP2-R3C post-arm sequence (manifest execution.postArm): [verifier --attempt -> audit] -> protected check -> pinned classifier -> supplement.
$X='<repo>'; $W='<worktree>'; $S='<scratch>\lp2b2'
$BK='<backup>'; $O="$X\outputs\g2_lp2b2_1_v2\experiment_v2c"; $H='e3569259efc0a8836b94a1ff61e1ced41b360ba8'
$vj='-'; $aj='-'
if ($Arm -ne 'E0') {
  $vj="$S\r3c\VERIFY_$Arm.json"; $aj="$S\r3c\AUDIT_$Arm.json"
  python -P "$X\scripts\g2\lp2b2v2c\lp2b2v2c_interface_verify_v2.py" --attempt "$O\$Arm\export" $X $vj | Select-Object -Last 1
  python -P "$X\scripts\g2\lp2b2v2\lp2b2v2_pilot_audit.py" "$O\$Arm\export" "$O\$Arm\ARM.json" "$X\outputs\g2_lp2b2_1_v1\wp0_freeze_v1" soft1 $aj 2>&1 | Select-Object -Last 1
}
python -I "$X\scripts\g2\lp2b2v2c\lp2b2v2c_r3b_protected.py" $X "$S\c$($Arm)P.json" $BK 'D:\' f04b3ca49cd7473c824ab2c5fef7826ac03b5eeb --previous "$S\c0P.json" | Select-Object -Last 1
$prevP=@(); $prevS=@()
if ($Arm -eq 'E1') { $prevP=@('--previous',"$S\r3c\PINNED_E0.json"); $prevS=@('--previous',"$S\r3c\SUPPLEMENT_E0.json") }
if ($Arm -eq 'E2') { $prevP=@('--previous',"$S\r3c\PINNED_E0.json","$S\r3c\PINNED_E1.json"); $prevS=@('--previous',"$S\r3c\SUPPLEMENT_E0.json","$S\r3c\SUPPLEMENT_E1.json") }
$a=@("$X\scripts\g2\lp2b2v2c\lp2b2v2c_experiment_accept.py",$Arm,"$O\$Arm","$O\$($Arm)_driver","$S\r3c\s_$Arm.log",$vj,$aj,"$S\c$($Arm)P.json",'1446','664a2d30083a',"$S\r3c\PINNED_$Arm.json") + $prevP
python -I @a
$b=@("$W\scripts\g2\lp2b2v2c\lp2b2v2c_experiment_supplement.py",$Arm,$X,"$O\$Arm","$O\$($Arm)_driver","$S\r3c\s_$Arm.log","$S\r3c\PINNED_$Arm.json",$vj,$aj,$H,"$S\r3c\SUPPLEMENT_$Arm.json") + $prevS
python -P @b
