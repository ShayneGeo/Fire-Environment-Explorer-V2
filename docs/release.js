/* Hosted release information. */
'use strict';
function feeInstallWebPanel(){const body=document.querySelector('#workspaceDialog .workspace-modal-body');if(!body||$('feeWebRelease'))return;const panel=document.createElement('section');panel.id='feeWebRelease';panel.innerHTML='<h3>Web application</h3><p>Version: <strong>2.0.0 Browser · FDOP Lab</strong></p><p class="small-note">This GitHub Pages edition runs locally in the browser. Updates are deployed by the website maintainer. Reload to use the latest version. Incidents and settings are stored in this browser.</p>';body.prepend(panel);}
const feeSettingsDialog=$('workspaceDialog');if(feeSettingsDialog)new MutationObserver(feeInstallWebPanel).observe(feeSettingsDialog,{childList:true});
