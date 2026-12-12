export const games=[{name:'The Forgotten Lab',kind:'platform',help:'Jump across the ruins, collect 3 relics and reach the portal.'},{name:'Lost in the Maze',kind:'maze',help:'Find your way to the exit. Use arrows, WASD or the direction buttons.'},{name:'Memory Vault',kind:'memory',help:'Turn over two cards at a time and match all four pairs.'},{name:'Circuit Breaker',kind:'circuit',help:'Switch on every circuit tile. Each press also toggles its neighbors.'},{name:'Star Catcher',kind:'catch',help:'Move your spaceship into the falling star’s lane. Catch five stars; missed stars can be retried.'}];
export const maze=["#############","#S..#.......#","#.#.#.#####.#","#.#...#...#.#","#.#####.#.#.#","#.......#...#","#####.#####.#","#...........E","#############"];
export const directions={up:[0,-1],down:[0,1],left:[-1,0],right:[1,0]};
export function mazeStart(){return{x:1,y:1,won:false};}
export function mazeMove(s,d){if(s.won||!directions[d])return s;const [dx,dy]=directions[d],x=s.x+dx,y=s.y+dy,c=maze[y]?.[x];return !c||c==='#'?s:{x,y,won:c==='E'};}
export const cards=["DATA","MODEL","DATA","DEPLOY","MODEL","CODE","DEPLOY","CODE"];
export function memoryStart(){return{open:[],matched:[],won:false};}
export function memoryFlip(s,i){if(s.won||s.open.length===2||s.open.includes(i)||s.matched.includes(i)||!Number.isInteger(i)||i<0||i>=cards.length)return s;const open=[...s.open,i];if(open.length===2&&cards[open[0]]===cards[open[1]]){const matched=[...s.matched,...open];return{open:[],matched,won:matched.length===cards.length};}return{...s,open};}
export function memoryClose(s){return{...s,open:[]};}
export const circuitSolution=[0,2,4,7];
export function circuitToggle(s,i){if(s.won||!Number.isInteger(i)||i<0||i>8)return s;const a=[...s.cells],x=i%3,y=Math.floor(i/3);for(const [dx,dy] of [[0,0],[1,0],[-1,0],[0,1],[0,-1]]){const nx=x+dx,ny=y+dy;if(nx>=0&&nx<3&&ny>=0&&ny<3)a[ny*3+nx]=!a[ny*3+nx];}return{cells:a,won:a.every(Boolean)};}
export function circuitStart(){let s={cells:Array(9).fill(true),won:false};for(const i of circuitSolution)s=circuitToggle({...s,won:false},i);return s;}
export const lanes=[0,3,1,4,2,1,3,0,4,2];
export function catchStart(){return{lane:2,target:lanes[0],frame:0,round:0,caught:0,missed:0,won:false};}
export function catchMove(s,lane){return s.won||!Number.isInteger(lane)||lane<0||lane>4?s:{...s,lane};}
export function catchTick(s){if(s.won)return s;if(s.frame<39)return{...s,frame:s.frame+1};const good=s.lane===s.target,caught=s.caught+Number(good),round=s.round+1;return{...s,frame:0,round,target:lanes[round%lanes.length],caught,missed:s.missed+Number(!good),won:caught>=5};}
