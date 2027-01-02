/* Public navigation events only. Never transmit search text, answers or purchaser paths. */
(function(root){
  "use strict";
  function publicPath(path) {
    return typeof path==="string" && (path==="/" ||
      /^\/(?:library|blog|reading|quiz|training|vocab|books|fans|collocations)(?:\/[a-z0-9_-]+)*\/$/i.test(path))
      && !/^\/vocab\/adult(?:\/|$)/i.test(path);
  }
  function category(path) {
    return path==="/"?"home":path.split("/")[1];
  }
  function classify(source, href, origin) {
    if (!publicPath(source)) return null;
    let url;
    try {url=new URL(href,new URL(source,origin));} catch (_) {return null;}
    if(url.origin===origin){
      if(url.pathname==="/books/" && url.hash==="#book-reading" && source!=="/books/")
        return {name:"book_detail_open",params:{source_section:category(source),source_path:source,destination:"/books/book-reading"}};
      if(!publicPath(url.pathname)||url.pathname===source) {
        if(url.pathname===source && source==="/books/" && /^#book-(reading|uscpa|legal)$/.test(url.hash))
          return {name:"book_detail_open",params:{source_section:"books",destination:"/books/"+url.hash.slice(1)}};
        return null;
      }
      const target=category(url.pathname);
      const name=target==="books"?"book_detail_open":
        ["reading","quiz","vocab","training","collocations"].includes(target)?"practice_open":
        target==="library"?"library_open":null;
      if(!name)return null;
      return {name,params:{source_section:category(source),source_path:source,destination:url.pathname}};
    }
    if(url.protocol==="https:"&&/^(?:www\.)?amazon\.(?:co\.jp|com)$/.test(url.hostname)){
      const match=url.pathname.match(/^\/(?:dp|gp\/product)\/([A-Z0-9]{10})(?:\/|$)/i);
      if(match){
        const tags=url.searchParams.getAll("tag");
        const affiliateStatus=tags.length>1?"ambiguous_tag":!tags[0]?"untagged":
          tags[0]==="kokeniwa-22"&&/^(?:www\.)?amazon\.co\.jp$/.test(url.hostname)?"site_tag":"other_tag";
        return {name:"book_store_click",params:{source_section:category(source),source_path:source,
          book_id:match[1].toUpperCase(),marketplace:url.hostname,affiliate_status:affiliateStatus}};
      }
    }
    return null;
  }
  const api={classify,publicPath};
  if(typeof module==="object"&&module.exports){module.exports=api;return;}
  const doc=root.document;
  if(!doc||root.KokeniwaAnalyticsEnabled!==true||typeof root.gtag!=="function")return;
  const source=root.location.pathname;
  if(!publicPath(source))return;
  const main=doc.getElementById("main");
  if(!main)return;
  function track(event){
    const a=event.target&&event.target.closest&&event.target.closest("a[href]");
    if(!a||!main.contains(a)||event.defaultPrevented)return;
    const hit=classify(source,a.href,root.location.origin);
    if(!hit)return;
    const params={...hit.params,page_location:root.location.origin+source,transport_type:"beacon"};
    root.gtag("event",hit.name,params);
    if(hit.name==="book_store_click"&&hit.params.affiliate_status==="site_tag")
      root.gtag("event","book_affiliate_click",params);
  }
  main.addEventListener("click",track);
  main.addEventListener("auxclick",e=>{if(e.button===1)track(e);});
})(typeof globalThis==="object"?globalThis:this);
