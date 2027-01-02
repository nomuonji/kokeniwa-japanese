const assert=require("node:assert/strict");
const {classify,publicPath}=require("../site/static/public-navigation.js");
const origin="https://example.test";
assert.equal(classify("/blog/test/","/vocab/n2/?search=private#x",origin).name,"practice_open");
assert.equal(classify("/blog/test/","/vocab/n2/?search=private#x",origin).params.destination,"/vocab/n2/");
assert.equal(classify("/blog/test/","/books/",origin).name,"book_detail_open");
assert.equal(classify("/books/","#book-reading",origin).params.destination,"/books/book-reading");
const store=classify("/books/","https://www.amazon.co.jp/dp/B0H8WJ25GS?tag=private",origin);
assert.equal(store.name,"book_store_click");
assert.equal(store.params.book_id,"B0H8WJ25GS");
assert.ok(!JSON.stringify(store).includes("private"));
for(const path of ["/kindle/bonus/","/vocab/adult/","/downloads/","/my-study/"]) {
 assert.equal(publicPath(path),false);
 assert.equal(classify(path,"/books/",origin),null);
 assert.equal(classify("/",""+path,origin),null);
}
assert.equal(classify("/","https://amazon.com.evil.test/dp/B0H8WJ25GS",origin),null);
assert.equal(classify("/library/","/library/?q=private",origin),null);
assert.equal(classify("/blog/test/","#section-1",origin),null);
console.log("Public navigation events: route safety, product identity and query exclusion OK");

const tagged=classify("/books/","https://www.amazon.co.jp/dp/B0HHG4MQ8X?tag=kokeniwa-22&ref=private#secret",origin);
assert.equal(tagged.params.affiliate_status,"site_tag");
assert.ok(!JSON.stringify(tagged).includes("kokeniwa-22"));
assert.ok(!JSON.stringify(tagged).includes("private"));
assert.equal(classify("/books/","https://www.amazon.com/dp/B0HHG4MQ8X?tag=kokeniwa-22",origin).params.affiliate_status,"other_tag");
assert.equal(classify("/books/","https://www.amazon.co.jp/dp/B0HHG4MQ8X?tag=a&tag=b",origin).params.affiliate_status,"ambiguous_tag");
assert.equal(classify("/books/","https://www.amazon.co.jp/dp/B0HHG4MQ8X",origin).params.affiliate_status,"untagged");

// Keep the workbook identity without attributing a US listing to the JP affiliate tag.
const readingBook=classify("/reading/113/","https://www.amazon.com/dp/B0H8WJ25GS","https://ja.kokeniwa.net");
assert.equal(readingBook.name,"book_store_click");
assert.equal(readingBook.params.affiliate_status,"untagged");
const readingDetail=classify("/reading/113/","/books/#book-reading","https://ja.kokeniwa.net");
assert.equal(readingDetail.params.destination,"/books/book-reading");
