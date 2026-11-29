% LP2-B2.1-WP2-R4A Ukrainian figures from the EXISTING raw exports and the gradation audit JSON (read-only; no CAD, NO generateMesh, NO FEM).
% 1 spatial distribution of elevated edge-neighbour ratios; 2 critical pairs in their local neighbourhoods; 3 tails by region; 4 size / shape
% decomposition, wake size profile with the size-field model for Hgrad 1.12 / 1.10 / 1.08 and the predicted T3 counts.
ex='<repo>';S='<scratch>\lp2b2\r4a';fo=fullfile(S,'figures');
try
 assert(~isfolder(fo),'FIG:Exists','Figure folder exists.');mkdir(fo);
 G=jsondecode(fileread(fullfile(S,'GRADATION_AUDIT.json')));set(groot,'defaultAxesFontName','Arial','defaultTextFontName','Arial','defaultAxesFontSize',8);
 a3=fullfile(ex,'outputs','g2_lp2b2_1_v2','interface_audit_v2c');I3=jsondecode(fileread(fullfile(a3,'INTERFACE_EXPORT_INDEX.json')));
 src={'S11_soft1','a3','S11_soft1';'S11_stiff13','a3','S11_stiff13';'H_S12_pilot','a3','S12_H_pilot';'E1','ex','E1';'E2','ex','E2'};M=struct();
 for i=1:size(src,1)
  if strcmp(src{i,2},'a3'),d=fullfile(a3,src{i,3});ix=I3.(src{i,3}).files;else,d=fullfile(ex,'outputs','g2_lp2b2_1_v2','experiment_v2c',src{i,3},'export');ix=jsondecode(fileread(fullfile(d,'RAW_INDEX.json')));end
  rd=@(n)rdf(d,ix,n);X=rd('X3');T=rd('T3');P=rd('crackPolyline');[r,mid,h]=pairs(X,T);M.(src{i,1})=struct('X',X,'T',T,'P',P,'r',r,'mid',mid,'h',h);
 end
 nm={'S11_soft1','S11_stiff13','H_S12_pilot','E1','E2'};lab={'S11 soft1 (прийнята)','S11 stiff13 (прийнята)','H, S12 (невдала, v2b)','E1 (v2, S11)','E2 (v2c, S11)'};
 % ---------------- 1 spatial distribution
 f=figure('Units','centimeters','Position',[1 1 18 20],'Color','w');
 for k=1:5
  subplot(3,2,k);hold on;axis equal;box on;Z=M.(nm{k});triplot(Z.T,Z.X(:,1),Z.X(:,2),'Color',[.85 .85 .85],'LineWidth',.1);
  plot(Z.P(:,1),Z.P(:,2),'k-','LineWidth',1.2);for dd=[6 10],Q=offsetCurve(Z.P,dd);plot(Q(:,1),Q(:,2),'--','Color',[.5 .2 .6],'LineWidth',.6);Q=offsetCurve(Z.P,-dd);plot(Q(:,1),Q(:,2),'--','Color',[.5 .2 .6],'LineWidth',.6);end
  s=Z.r>1.4;scatter(Z.mid(s,1),Z.mid(s,2),12,Z.r(s),'filled');[~,j]=max(Z.r);plot(Z.mid(j,1),Z.mid(j,2),'mo','MarkerSize',11,'LineWidth',1.6);
  colormap(parula);caxis([1.4 1.9]);xlim([70 135]);ylim([0 80]);title(sprintf('%s: макс. %.3f',lab{k},max(Z.r)));xlabel('x, мм');ylabel('y, мм');
 end
 subplot(3,2,6);axis off;cb=colorbar('Location','west');caxis([1.4 1.9]);cb.Label.String='відношення сусідів через спільне ребро (> 1,4)';
 text(.25,.6,{'штрих: смуга 6–10 мм від ламаної тріщини','коло: найгірша пара сітки','блок поблизу вершини виключено з карти'},'FontSize',8);
 exportgraphics(f,fullfile(fo,'LP2B2_R4A_spatial_ua.png'),'Resolution',200);close(f)
 % ---------------- 2 critical pairs
 f=figure('Units','centimeters','Position',[1 1 18 16],'Color','w');ks={'S11_soft1','S11_stiff13','E1','E2'};kl={'S11 soft1','S11 stiff13','E1','E2'};
 for k=1:4
  subplot(2,2,k);hold on;axis equal;box on;Z=M.(ks{k});tp=G.meshes.(ks{k}).topPairs(1);c=tp.midpoint_mm(:).';
  patch('Faces',Z.T,'Vertices',Z.X,'FaceVertexCData',Z.h,'FaceColor','flat','EdgeColor',[.35 .35 .35],'LineWidth',.2);caxis([.8 3]);colormap(parula);
  xs=tp.small.xy;xl=tp.large.xy;patch(xs(:,1),xs(:,2),'w','FaceAlpha',0,'EdgeColor','r','LineWidth',2);patch(xl(:,1),xl(:,2),'w','FaceAlpha',0,'EdgeColor','m','LineWidth',2);
  text(mean(xs(:,1)),mean(xs(:,2)),sprintf('%.2f',tp.small.h_mm),'Color','r','FontWeight','bold','HorizontalAlignment','center');text(mean(xl(:,1)),mean(xl(:,2)),sprintf('%.2f',tp.large.h_mm),'Color','m','FontWeight','bold','HorizontalAlignment','center');
  plot(Z.P(:,1),Z.P(:,2),'k-','LineWidth',1.2);xlim(c(1)+[-5 5]);ylim(c(2)+[-5 5]);cb=colorbar;cb.Label.String='найдовше ребро h, мм';
  title({sprintf('%s: відношення %.3f, %.2f мм від ламаної',kl{k},tp.ratio,tp.distPolyline_mm),sprintf('розмір %.0f%%, форма %.0f%%',100*tp.decomposition.sizeShare,100*tp.decomposition.shapeShare)});xlabel('x, мм');ylabel('y, мм');
 end
 exportgraphics(f,fullfile(fo,'LP2B2_R4A_critical_pairs_ua.png'),'Resolution',200);close(f)
 % ---------------- 3 tails by region
 regs={'nearTip','ringZone','wake_0_2mm','wake_2_4mm','wake_4_6mm','wake_6_8mm','wake_8_10mm','wake_10_15mm','farExterior'};rl={'вершина <15','кільця <5','0–2','2–4','4–6','6–8','8–10','10–15','далека зона'};
 all7=fieldnames(G.meshes);V=zeros(numel(regs),numel(all7));Mx=V;
 for k=1:numel(all7),for j=1:numel(regs),q=G.meshes.(all7{k}).regions.(regs{j});V(j,k)=1000*q.above1_5/q.pairs;Mx(j,k)=q.max;end,end
 f=figure('Units','centimeters','Position',[1 1 18 13],'Color','w');
 subplot(2,1,1);bar(V);set(gca,'XTickLabel',rl);ylabel('пар > 1,5 на 1000 пар');grid on;legend(strrep(all7,'_','\_'),'NumColumns',4,'FontSize',7,'Location','northwest');title('Частота підвищених відношень за зонами (зони смуги — відстань до ламаної, мм)');
 subplot(2,1,2);bar(Mx);set(gca,'XTickLabel',rl);ylabel('максимум відношення');ylim([1.3 1.9]);yline(1.8,'k--','1,8');grid on;title('Максимум за зонами');
 exportgraphics(f,fullfile(fo,'LP2B2_R4A_regions_ua.png'),'Resolution',200);close(f)
 % ---------------- 4 decomposition, wake profile and the proposed grading
 f=figure('Units','centimeters','Position',[1 1 18 14],'Color','w');
 subplot(2,2,1);hold on;box on;grid on;cl=lines(numel(all7));
 for k=1:numel(all7),tp=G.meshes.(all7{k}).topPairs;sz=arrayfun(@(t)t.decomposition.sizeTerm_0p5lnAreaRatio,tp);sh=arrayfun(@(t)t.decomposition.shapeTerm_lnShapeRatio,tp);plot(sz,sh,'o','Color',cl(k,:),'MarkerFaceColor',cl(k,:),'MarkerSize',4);end
 xx=linspace(0,.7,10);plot(xx,log(1.8)-xx,'k--');text(.05,log(1.8)-.02,'ln 1,8');xlabel('розмір: 0,5 ln(A_{в}/A_{м})');ylabel('форма: ln(s_{в}/s_{м})');title('Внески розміру і форми (8 найгірших пар)');
 legend(strrep(all7,'_','\_'),'FontSize',6,'Location','northeast');
 subplot(2,2,2);hold on;box on;grid on;
 for k=1:numel(all7),pf=G.meshes.(all7{k}).wakeProfile;d=arrayfun(@(p)mean(p.d_mm),pf);hm=arrayfun(@(p)nan2(p.hMedian),pf);plot(d,hm,'-','Color',cl(k,:));end
 fm=G.meshes.E2.modelFitted;dd=linspace(0,20,100);lw=[2 1.4 .8];gs=[1.12 1.10 1.08];for q=1:3,plot(dd,fm.kappa*min(6,0.4+(gs(q)-1)*dd/fm.c),'k-','LineWidth',lw(q));end
 xline([6 10],':');xlabel('відстань до ламаної тріщини, мм');ylabel('медіана h у сліді, мм');title({'Профіль розміру в сліді;','модель \kappa(0,4 + (g-1)d/c): g = 1,12 / 1,10 / 1,08'});
 subplot(2,2,3);hold on;box on;grid on;
 for k=1:numel(all7),pf=G.meshes.(all7{k}).wakeProfile;d=arrayfun(@(p)mean(p.d_mm),pf);mr=arrayfun(@(p)nan2(p.pairMaxRatio),pf);plot(d,mr,'.-','Color',cl(k,:));end
 yline(1.8,'k--','1,8');xline([6 10],':');xlabel('відстань до ламаної тріщини, мм');ylabel('макс. відношення в смузі 0,5 мм');title('Максимум відношення вздовж сліду');ylim([1.2 1.9]);
 subplot(2,2,4);hold on;box on;grid on;pt=zeros(numel(all7),3);for k=1:numel(all7),p=G.meshes.(all7{k}).modelFitted.predictedT3;pt(k,:)=[p.x1_12 p.x1_1 p.x1_08];end
 b=bar(pt/1000);yline(40,'r--');text(.6,40.6,'бюджет 40 000','Color','r','FontSize',7);set(gca,'XTick',1:numel(all7),'XTickLabel',strrep(all7,'_','\_'),'XTickLabelRotation',35);ylabel('прогноз T3, тис. (підігнана модель)');legend({'Hgrad 1,12','1,10 (рекомендовано)','1,08'},'FontSize',7,'Location','southoutside','NumColumns',3);title('Прогноз кількості елементів');ylim([25 46]);
 exportgraphics(f,fullfile(fo,'LP2B2_R4A_grading_ua.png'),'Resolution',200);close(f)
 fprintf('FIGURES_R4A done\n');
catch ME
 fprintf(2,'FIGURES_R4A_ERROR %s: %s\n',ME.identifier,ME.message);disp(getReport(ME));
end
function v=nan2(x),if isempty(x),v=NaN;else,v=x;end,end
function x=rdf(d,ix,n)
k=find(strcmp({ix.file},[n '.f64']));fid=fopen(fullfile(d,ix(k).file),'r','l');x=fread(fid,inf,'float64');fclose(fid);x=reshape(x,ix(k).shape(:).');
end
function [r,mid,h]=pairs(X,T)
h=max([vecnorm(X(T(:,2),:)-X(T(:,1),:),2,2),vecnorm(X(T(:,3),:)-X(T(:,2),:),2,2),vecnorm(X(T(:,1),:)-X(T(:,3),:),2,2)],[],2);
E=sort([T(:,[1 2]);T(:,[2 3]);T(:,[3 1])],2);el=repmat((1:size(T,1)).',3,1);[~,~,ic]=unique(E,'rows');[s,o]=sort(ic);d=find(s(2:end)==s(1:end-1));a=el(o(d));b=el(o(d+1));
blk=a<=2916&b<=2916;a=a(~blk);b=b(~blk);dd=d(~blk);r=max(h(a)./h(b),h(b)./h(a));Ee=E(o(dd),:);mid=.5*(X(Ee(:,1),:)+X(Ee(:,2),:));
end
function Q=offsetCurve(P,d)
t=diff(P);t=t./vecnorm(t,2,2);n=[-t(:,2),t(:,1)];Q=[];for k=1:size(t,1),Q=[Q;P(k,:)+d*n(k,:);P(k+1,:)+d*n(k,:)];end %#ok<AGROW>
end
