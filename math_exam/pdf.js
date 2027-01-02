const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),d=__dirname;console.log(b.version());
await Promise.all([['exam','math_exam_third_intermediate'],['answers','math_exam_answers']].map(async([h,o])=>{const p=await b.newPage();await p.goto(`file://${d}/${h}.html`);await p.pdf({path:`${d}/${o}.pdf`,preferCSSPageSize:true,printBackground:true})}));await b.close()})()
