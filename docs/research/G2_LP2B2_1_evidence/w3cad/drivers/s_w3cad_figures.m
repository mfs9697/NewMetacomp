% LP2-B2.1-WP3-CAD figures of the four ACTUAL S12 CAD constructions (true scale, axis equal). Plots ONLY recorded arrays: the exported
% decomposed geometry dl.f64 and the arm records (envelope, seed record, polyline, parent polygons) of outputs/g2_lp2b2_1_w3/campaign/cad/<case>.
% No CAD, mesh or solver function is called; the session is profiled and the counts are written with the figure index.
ex='C:\Users\Mikhailo\Documents\GitHub\NewMetacomp_a0_exec';C=fullfile(ex,'outputs','g2_lp2b2_1_w3','campaign');od=fullfile(C,'figures');
assert(~isfolder(od),'FIG:Exists','figures folder exists');mkdir(od);addpath(fullfile(ex,'matlab','g2'));
cases={'H','stiff13','soft2','soft1'};titles={'H (без активних кілець)','stiff13 (кільця 1 і 3 жорсткі)','soft2 (кільце 2 податливе)','soft1 (кільце 1 податливе)'};
profile clear;profile('on','-nohistory');IX=struct('file',{},'case',{},'view',{});
col=struct('env',[0.85 0.33 0.10],'ring',[0 0.45 0.74],'hole',[0.3 0.3 0.3],'other',[0.55 0.55 0.55],'crack',[0.75 0 0.75],'seed',[0 0.6 0]);
for k=1:4
 cs=cases{k};A=jsondecode(fileread(fullfile(C,'cad',cs,'ARM.json')));fid=fopen(fullfile(C,'cad',cs,'export','dl.f64'),'r','l');D=reshape(fread(fid,inf,'float64'),10,[]);fclose(fid);
 E=A.envelope;T=E.tip_mm(:)';c1=E.centre_mm(:)';P=A.polyline_mm;S=A.v2d.seedRecord;
 cen=[152.4 69.85;152.4 120.65;152.4 171.45];
 typ=repmat({'other'},1,size(D,2));
 for j=1:size(D,2)
  if D(1,j)==1
   if abs(D(10,j)-15)<=1e-12||abs(D(10,j)-20.05)<=1e-12,typ{j}='env';elseif abs(D(10,j)-19.05)<=1e-12,typ{j}='ring';elseif abs(D(10,j)-6.35)<=1e-12,typ{j}='hole';end
  elseif D(1,j)==2&&isTangent(D(:,j),T,c1)
   typ{j}='env';
  end
 end
 views={'full',[0 508 0 203.2];'envelope',[T(1)-18 c1(1)+23 c1(2)-23 c1(2)+23];'crossing',[]};
 % crossing view: centred on the forced (envelope) seed pair
 fs=find(S.forcedId>=10,1);if ~isempty(fs),q=mean([S.upperSeed(fs,:);S.lowerSeed(fs,:)],1);views{3,2}=[q(1)-1.2 q(1)+1.2 q(2)-0.9 q(2)+0.9];else,views(3,:)=[];end
 for v=1:size(views,1)
  f=figure('Visible','off','Color','w','Units','centimeters','Position',[0 0 24 16]);hold on;axis equal;box on
  for j=1:size(D,2),xy=edgexy(D(:,j));plot(xy(:,1),xy(:,2),'-','Color',col.(typ{j}),'LineWidth',lw(typ{j},views{v,1}));end
  plot(P(:,1),P(:,2),'-','Color',col.crack,'LineWidth',1.4);plot(T(1),T(2),'o','MarkerFaceColor',col.crack,'MarkerEdgeColor','k','MarkerSize',5);
  if strcmp(views{v,1},'crossing')
   plot(S.upperSeed(:,1),S.upperSeed(:,2),'.','Color',col.seed,'MarkerSize',12);plot(S.lowerSeed(:,1),S.lowerSeed(:,2),'.','Color',col.seed,'MarkerSize',12);
   plot(S.upperSeed(fs,1),S.upperSeed(fs,2),'s','MarkerEdgeColor','k','MarkerFaceColor',col.env,'MarkerSize',8);plot(S.lowerSeed(fs,1),S.lowerSeed(fs,2),'s','MarkerEdgeColor','k','MarkerFaceColor',col.env,'MarkerSize',8);
  end
  axis(views{v,2});xlabel('x, мм');ylabel('y, мм');
  switch views{v,1}
   case 'full',ttl='повна пластина 508 × 203,2 мм';case 'envelope',ttl='оболонка E = conv[D(T,15) ∪ D(c_1,20,05)], кільце 1 та отвір 1';otherwise,ttl='перетин берегів тріщини з оболонкою (примусові затравки — квадрати)';
  end
  title(sprintf('S12 %s: %s',titles{k},ttl),'FontWeight','normal');
  h=[plot(nan,nan,'-','Color',col.env,'LineWidth',1.6),plot(nan,nan,'-','Color',col.ring,'LineWidth',1.2),plot(nan,nan,'-','Color',col.hole,'LineWidth',1.2),plot(nan,nan,'-','Color',col.other),plot(nan,nan,'-','Color',col.crack,'LineWidth',1.4)];
  legend(h,{'оболонка (дуги r=15, 20,05 і дотичні)','межа кільця (76 підарок)','межа отвору (152 підарки)','інші ребра CAD','ламана тріщини S12'},'Location','bestoutside');
  fn=sprintf('W3CAD_%s_%s.png',cs,views{v,1});exportgraphics(f,fullfile(od,fn),'Resolution',200);close(f);IX(end+1)=struct('file',fn,'case',cs,'view',views{v,1}); %#ok<SAGROW>
 end
end
profile off;p=profile('info');fn_={p.FunctionTable.FunctionName};nc=[p.FunctionTable.NumCalls];cnt=@(pat)sum(nc(~cellfun(@isempty,regexp(fn_,pat,'once'))));
R=struct('figures',IX,'calls',struct('decsg',cnt('(^|\W)decsg$'),'geometryFromEdges',cnt('geometryFromEdges'),'generateMesh',cnt('generateMesh'),'createpde',cnt('createpde'),'exterior',cnt('exterior_mesh$')));
for i=1:numel(IX),R.figures(i).sha256=lower(g2_sha256_file(fullfile(od,IX(i).file)));end
fid=fopen(fullfile(od,'FIGURES.json'),'w');fwrite(fid,jsonencode(R,'PrettyPrint',true),'char');fclose(fid);
fprintf('FIGURES %d decsg=%d geometryFromEdges=%d generateMesh=%d createpde=%d\n',numel(IX),R.calls.decsg,R.calls.geometryFromEdges,R.calls.generateMesh,R.calls.createpde);
function xy=edgexy(d)
if d(1)==2,xy=[d(2) d(4);d(3) d(5)];return,end
a0=atan2(d(4)-d(9),d(2)-d(8));a1=atan2(d(5)-d(9),d(3)-d(8));da=mod(a1-a0,2*pi);if da==0,da=2*pi;end
t=a0+linspace(0,da,max(8,ceil(da/0.01)));xy=[d(8)+d(10)*cos(t(:)),d(9)+d(10)*sin(t(:))];
end
function ok=isTangent(d,T,c1)
dd=norm(c1-T);u=(c1-T)/dd;up=[-u(2) u(1)];sa=(20.05-15)/dd;ca=sqrt(1-sa^2);ok=false;
for s=[1 -1]
 nu=-sa*u+s*ca*up;a=T+15*nu;b=c1+20.05*nu;v=b-a;L=norm(v);
 dist=@(p)abs(v(1)*(p(2)-a(2))-v(2)*(p(1)-a(1)))/L;ok=ok||(dist(d([2 4])')<=1e-9&&dist(d([3 5])')<=1e-9);
end
end
function w=lw(t,view)
w=0.8;if any(strcmp(t,{'env','ring','hole'})),w=1.4;end;if strcmp(view,'full'),w=w*0.8;end
end
