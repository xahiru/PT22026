// Run in a clean Linux checkout with Docker, Chrome and Playwright.
const {execSync} = require('node:child_process');
const {chromium} = require('playwright');
const assert = require('node:assert/strict');
require('fs').mkdirSync('screenshots',{recursive:true});
function run(cmd, cwd='.', capture=false) {
  console.log(cmd);
  return execSync(cmd,{cwd,encoding:'utf8',stdio:capture?'pipe':'inherit'});
}
const stacks=['wordpress','students'];
const compose=(dir,args)=>run('docker compose '+args,dir);
const waitFor = url => run("curl -fsSL --retry 35 --retry-delay 2 --retry-all-errors --max-time 8 "+url+" -o /dev/null");
async function verify(page) {
  page.setDefaultTimeout(12000);
  const shot = name=>page.screenshot({path:'screenshots/'+name+'.png',fullPage:true});
  const visit=async(port,path='/')=>{
    const url='http://localhost:'+port+path;
    waitFor(url);
    await page.goto(url);
  };
  const see = text=>page.getByText(text,{exact:false}).first().waitFor();
  const click = text=>page.getByRole('button',{name:text}).first().click();
  const field = (key,value)=>page.fill('[name='+key+']',value);
  const launch='docker run -d --name portfolio -p 127.0.0.1:8081:80 portfolio';
  run('docker build -t portfolio portfolio');
  run(launch);
  run('docker ps && docker stop -t 2 portfolio && docker rm portfolio');
  run('docker build -t portfolio portfolio');
  run(launch);
  await visit(8081);
  await see('Study forecast');
  await shot('portfolio');
  compose('wordpress','up -d');
  compose('students','up -d --build');
  run('docker build -t predict predict');
  run('docker run -d --name predict -p 127.0.0.1:8085:5000 predict');
  run('docker cp predict:/app/model.json predict/model.json');
  await visit(8085);
  await click('Estimate score');
  await see('/ 100');
  const previous = await page.locator('meter').getAttribute('value');
  run('docker logs predict && docker stop -t 2 predict && docker start predict');
  await visit(8085);
  await field('hours','6');
  await click('Estimate score');
  await see('/ 100');
  assert(Number(await page.locator('meter').getAttribute('value'))>Number(previous));
  await shot('forecast');
  await visit(8083);
  for(const name of ['Lina Chen','Omar Ali','Sara Kim','Test record']){
    await field('name',name);
    await field('course','Web design');
    await click('Add student');
    await see(name);
  }
  await page.locator('li').last().getByText('Delete').click();
  await see('3 enrolled');
  await page.getByText('Edit').first().click();
  await field('course','Database systems');
  await shot('edit');
  await click('Save changes');
  await see('Database systems');
  compose('wordpress','logs setup');
  await visit(8082);
  await see('Study together');
  for(const dir of stacks){
    compose(dir,'ps');
    compose(dir,'down -t 3');
    compose(dir,'up -d');
  }
  await visit(8083);
  await see('Database systems');
  await see('3 enrolled');
  await shot('students');
  for (const [path,title,name] of [['/','Study together','home'],['/?pagename=workshops','Tuesday','workshops'],['/?pagename=about','About the group','about']]){
    await visit(8082,path);
    await see(title);
    await shot(name);
  }

  const ps="docker ps --format 'table {{.Names}}\\t{{.Image}}\\t{{.Status}}\\t{{.Ports}}'";
  const output=run(ps,'.',true);
  console.log(output);
  assert.equal(output.trim().split('\n').length - 1,6);
  await page.goto('about:blank');
  await page.setContent('<body style="padding:30px;background:#11232c;color:#ccf8ee"><pre style="font:16px/2 monospace"></pre></body>');
  await page.locator('pre').evaluate((el,t)=>el.textContent=t,'$ '+ps+'\n\n'+output);
  await shot('containers');
}
(async()=>{
  const browser=await chromium.launch({channel:'chrome'});
  try {await verify(await browser.newPage({viewport:{width:1440,height:900}}));}
  finally {await browser.close();}
})().catch(error=>{
  console.error(error);
  for(const dir of stacks) try {compose(dir,'logs --tail 12');} catch {}
  process.exitCode=1;
});
