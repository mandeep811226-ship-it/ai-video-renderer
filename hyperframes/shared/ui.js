/* Shared scene UI helpers for HyperFrames compositions. */
(function(global){
  "use strict";
  function required(selector, root){const node=(root||document).querySelector(selector);if(!node)throw new Error("Missing shared UI target: "+selector);return node;}
  global.MotionUI={
    setScene({phase,title,caption},root){
      if(phase!==undefined)required("#phase",root).textContent=phase;
      if(title!==undefined)required("#strokeTitle",root).textContent=title;
      if(caption!==undefined)required("#caption",root).textContent=caption;
    },
    setProgress(percent,root){required("#fill",root).style.width=Math.max(0,Math.min(100,percent))+"%";},
    setLabel(selector,text,root){required(selector,root).textContent=text;}
  };
})(window);
