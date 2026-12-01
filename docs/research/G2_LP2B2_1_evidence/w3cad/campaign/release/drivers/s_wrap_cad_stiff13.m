% WP3-CAD wrapper (operational; frozen in the execution manifest). Runs the instantiated W3A driver unchanged with run(), then reads the
% profiler table of THE SAME session (left by g2_lp2b2w3a_launch) to report createpde separately: rows, calls and parent functions, and the
% g2_pde_toolbox_preflight calls (empty toolbox probe) versus the CAD geometry model. No CAD, mesh or solver call of its own.
% Placeholders: <repo>\outputs\g2_lp2b2_1_w3\campaign\release\drivers\s_cad_stiff13.m (instantiated driver path), <repo>\outputs\g2_lp2b2_1_w3\campaign\checks\stiff13\PROFILE_DETAIL.json (PROFILE_DETAIL.json path).
run('<repo>\outputs\g2_lp2b2_1_w3\campaign\release\drivers\s_cad_stiff13.m');
try
 p=profile('info');T=p.FunctionTable;fn={T.FunctionName};nc=[T.NumCalls];
 ic=find(~cellfun(@isempty,regexp(fn,'createpde','once')));par={};
 for j=ic,for q=1:numel(T(j).Parents),par{end+1}=fn{T(j).Parents(q).Index};end,end %#ok<AGROW>
 cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn,pat,'once'))));
 D=struct('createpdeRows',{fn(ic)},'createpdeCalls',sum(nc(ic)),'createpdeParents',{unique(par)},'preflightProbeCalls',sum(nc(strcmp(fn,'g2_pde_toolbox_preflight'))), ...
  'decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'),'generateMesh',cnt('generateMesh'),'exteriorV2d',cnt('^g2_lp2b2v2d_exterior_mesh$'), ...
  'circleSubdivide',cnt('circle_subdivide'),'join',cnt('_join$'),'profiledFunctions',numel(fn));
 fid=fopen('<repo>\outputs\g2_lp2b2_1_w3\campaign\checks\stiff13\PROFILE_DETAIL.json','w');fwrite(fid,jsonencode(D,'PrettyPrint',true),'char');fclose(fid);
 fprintf('PROFILE_DETAIL createpde=%d parents=[%s] preflightProbe=%d decsg=%d geometryFromEdges=%d generateMesh=%d\n',D.createpdeCalls,strjoin(D.createpdeParents,','),D.preflightProbeCalls,D.decsg,D.geometryFromEdges,D.generateMesh);
catch ME
 fprintf(2,'PROFILE_DETAIL_ERROR %s: %s\n',ME.identifier,ME.message);
end
