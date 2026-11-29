function I=g2_lp2b2v2b_init(C,varargin)
%G2_LP2B2V2B_INIT  Pilot initialization of LP2-B2.1-WP2-R1 (v2b): the vendor-path initialization of the accepted drivers, verified.
%  I = g2_lp2b2v2b_init(C)                      production: addpath(fullfile(C.here,'vendor_p010_a14d8872'),'-begin') then verify
%  I = g2_lp2b2v2b_init(C,'VerifyOnly',true)    verification of the CURRENT path only (regression controls; no addpath)
% C = g2_lp2b1s11_context('Preflight',false) (its source lock already requires the accepted g2 source digest, which includes the vendor
% folder). The line is identical to the accepted drivers (g2_lp2b1s11_admit line 19, g2_lp2b1s11_wp1 line 18, g2_lp2a3_run lines 59/167,
% g2_lp2b1eq_geometry line 22). Verification (I.pass is the conjunction):
%  resolvedIsPinnedFile  which('main_m1i_increment_ring_geometry_only') == <C.here>/vendor_p010_a14d8872/main_m1i_increment_ring_geometry_only.m
%                        (the exact test of the unchanged guard in g2_kinked_regular_block)
%  fileSHA256            SHA-256 of the resolved file == 03e45ca2... (pinned)
%  vendorDigest          SHA-256 over 'name sha' lines of the six vendor .m files == f4e82482... (pinned)
%  noShadow              exactly one main_m1i_increment_ring_geometry_only on the MATLAB path (which -all)
% A failing verification is a HOLD before any folder, CAD or mesh. Nothing here builds geometry.
ip=inputParser;addParameter(ip,'VerifyOnly',false,@islogical);parse(ip,varargin{:});
PIN_FILE='03e45ca26bfabf2a9c5ab7b83d693d7abf4eeb655f84a32db03a24cffcafe4aa';PIN_DIR='f4e82482ba8d1c2d1bb78786ecfd4ea13920377c30a804321896c713fa955fb6';
vd=fullfile(C.here,'vendor_p010_a14d8872');expected=fullfile(vd,'main_m1i_increment_ring_geometry_only.m');
if ~ip.Results.VerifyOnly,addpath(vd,'-begin');end
w=which('main_m1i_increment_ring_geometry_only');all_=which('main_m1i_increment_ring_geometry_only','-all');
fs=dir(fullfile(vd,'*.m'));nm=sort({fs.name});ln=cell(numel(nm),1);for k=1:numel(nm),ln{k}=sprintf('%s %s',nm{k},lower(g2_sha256_file(fullfile(vd,nm{k}))));end
dg=lower(reshape(dec2hex(typecast(java.security.MessageDigest.getInstance('SHA-256').digest(uint8(strjoin(ln,newline))),'uint8'),2).',1,[]));
fsha='';if ~isempty(w)&&isfile(w),fsha=lower(g2_sha256_file(w));end
I=struct('mode',ternary(ip.Results.VerifyOnly,'verifyOnly','production'),'line','addpath(fullfile(C.here,''vendor_p010_a14d8872''),''-begin'')', ...
 'resolved',w,'expected',expected,'resolvedAll',{all_},'fileSHA256',fsha,'vendorDigest',dg,'pinnedFileSHA256',PIN_FILE,'pinnedVendorDigest',PIN_DIR);
I.checks=struct('resolvedIsPinnedFile',strcmpi(w,expected),'fileSHA256',strcmp(fsha,PIN_FILE),'vendorDigest',strcmp(dg,PIN_DIR),'noShadow',numel(all_)==1);
I.pass=all(cell2mat(struct2cell(I.checks)));
end
function v=ternary(c,a,b),if c,v=a;else,v=b;end,end
