import {initial,dispatch,actions,describe,ROOMS} from './model.mjs';
import {makeScene} from './scene.mjs';
export function createPlay(T,aspect=1.5,onEffect=()=>{}){
 let state=initial(),view=makeScene(T,state,aspect),dead=false,previousView=null;
 function releasePrevious(){previousView?.dispose();previousView=null;}
 function replace(retain=false){const next=makeScene(T,state,aspect);releasePrevious();if(retain)previousView=view;else view.dispose();view=next;}
 function act(id,retain=false){if(dead)return null;const previous=state,{state:next,effect}=dispatch(state,id);state=next;if(previous!==state)replace(retain&&previous.room!==state.room);if(effect)onEffect(effect,previous.room!==state.room);return effect;}
 function pick(ndc){return view.hit(ndc);}
 return {get state(){return state;},get view(){return view;},get previousView(){return previousView;},releasePrevious,get actions(){return actions(state);},get description(){return describe(state);},get room(){return ROOMS[state.room];},act,pick,resize(a){if(dead||!Number.isFinite(a)||a<=0)return;aspect=a;replace();},dispose(){if(!dead){dead=true;releasePrevious();view.dispose();}}};
}
