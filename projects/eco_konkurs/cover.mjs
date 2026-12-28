import {createRequire} from 'module';const {chromium}=createRequire(import.meta.url)('playwright');
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto(new URL('cover.html',import.meta.url).href);await p.waitForTimeout(400);await p.screenshot({path:process.argv[2]});await b.close();
