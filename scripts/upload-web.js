// TODO: send every file in web/ to the website's S3 bucket, so the page can be opened from the bucket.
//   - PutObjectCommand from @aws-sdk/client-s3 (already in package.json), one call per file
//   - every file needs the right ContentType (text/html, text/css, text/javascript):
//     without it the browser downloads index.html instead of showing it
//   - MiniStack wants the bucket name in the path: new S3Client({ forcePathStyle: true })
//   - at the end, print the address of the page, with ?api=<the API's URL> (see npm run url)
// Run it with: ./bin/npm run upload

// Sends every file in web/ to the website's S3 bucket. Run it with: ./bin/npm run upload
import { execSync } from "node:child_process";
import { readdirSync, readFileSync } from "node:fs";
import { extname } from "node:path";
import { PutObjectCommand, S3Client } from "@aws-sdk/client-s3";

const BUCKET = "ev-chargers-web-local";
const CONTENT_TYPES = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript" };

// MiniStack wants the bucket name in the path.
const s3 = new S3Client({ forcePathStyle: true });

for (const file of readdirSync("web")) {
  await s3.send(
    new PutObjectCommand({
      Bucket: BUCKET,
      Key: file,
      Body: readFileSync(`web/${file}`),
      ContentType: `${CONTENT_TYPES[extname(file)]}; charset=utf-8`,
    }),
  );
  console.log(`Uploaded ${file}`);
}

// The address of the page, with the API's URL in ?api=
const info = execSync("serverless info --stage local", { encoding: "utf8" });
const apiId = info.match(/https:\/\/([a-z0-9]+)\.execute-api/)?.[1];
if (!apiId) throw new Error("API not found, run deploy first");
const apiUrl = `http://${apiId}.execute-api.localhost:4566`;

console.log(`http://${BUCKET}.s3-website.localhost:4566/index.html?api=${apiUrl}`);

