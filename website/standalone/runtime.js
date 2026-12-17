/* Runtime kecil pengganti runtime canvas Claude untuk versi mandiri Recipify.
 *
 * Template (markup <x-dc>) sudah diubah jadi pohon JSON oleh scripts/export_website.py:
 *   node = "teks"  |  [tag, {atribut}, [anak...]]
 * Teks dan atribut boleh berisi {{nama.titik}} yang dicari di hasil renderVals().
 * <sc-if value="{{x}}"> dan <sc-for list="{{xs}}" as="item"> didukung.
 * Komponen ditulis seperti di canvas: class Component extends DCLogic { renderVals() {...} }.
 * Render & diff DOM memakai Preact (global `preact`).
 */
(function () {
  var h = preact.h;
  var HOLE = /\{\{\s*([^}]+?)\s*\}\}/g;
  var SINGLE = /^\{\{\s*([^}]+?)\s*\}\}$/;

  function lookup(path, scopes) {
    var parts = path.split('.');
    for (var i = scopes.length - 1; i >= 0; i--) {
      var s = scopes[i];
      if (s != null && Object.prototype.hasOwnProperty.call(s, parts[0])) {
        var v = s[parts[0]];
        for (var j = 1; j < parts.length && v != null; j++) v = v[parts[j]];
        return v;
      }
    }
    return undefined;
  }
  function str(v) { return v == null ? '' : String(v); }
  function resolve(text, scopes) {
    var m = SINGLE.exec(text);
    if (m) return lookup(m[1], scopes);
    return text.replace(HOLE, function (_, p) { return str(lookup(p, scopes)); });
  }
  function hasHole(text) { return text.indexOf('{{') >= 0; }

  function build(node, scopes, out) {
    if (typeof node === 'string') {
      out.push(hasHole(node) ? node.replace(HOLE, function (_, p) { return str(lookup(p, scopes)); }) : node);
      return;
    }
    var tag = node[0], attrs = node[1], kids = node[2];
    if (tag === 'sc-if') {
      if (resolve(attrs.value || '', scopes)) buildKids(kids, scopes, out);
      return;
    }
    if (tag === 'sc-for') {
      var list = resolve(attrs.list || '', scopes) || [];
      var as = attrs.as || 'item';
      for (var i = 0; i < list.length; i++) {
        var sc = {}; sc[as] = list[i];
        buildKids(kids, scopes.concat([sc]), out);
      }
      return;
    }
    var props = {};
    var isText = (tag === 'input' && !/^(checkbox|radio)$/.test(attrs.type || '')) || tag === 'textarea';
    for (var k in attrs) {
      if (k.indexOf('hint-') === 0) continue;
      var raw = attrs[k];
      var v = hasHole(raw) ? resolve(raw, scopes) : raw;
      var name = k;
      if (k === 'onChange' && isText) name = 'onInput';
      else if (k === 'for') name = 'htmlFor';
      if (/^on[A-Z]/.test(name) && typeof v !== 'function') continue;
      if ((k === 'disabled' || k === 'checked') && typeof v === 'string') v = v !== 'false' && v !== '';
      props[name] = v;
    }
    var children = [];
    buildKids(kids, scopes, children);
    out.push(h.apply(null, [tag, props].concat(children)));
  }
  function buildKids(kids, scopes, out) { for (var i = 0; i < kids.length; i++) build(kids[i], scopes, out); }

  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (patch) {
    if (typeof patch === 'function') patch = patch(this.state);
    if (patch) Object.assign(this.state, patch);
    if (this.__schedule) this.__schedule();
  };
  window.DCLogic = DCLogic;

  window.mountDC = function (Component, tree, root) {
    var inst = new Component({});
    var mounted = false, queued = false;
    function render() {
      queued = false;
      var out = [];
      buildKids(tree, [inst.renderVals()], out);
      preact.render(h(preact.Fragment, null, out), root);
      if (!mounted) { mounted = true; if (inst.componentDidMount) inst.componentDidMount(); }
      else if (inst.componentDidUpdate) inst.componentDidUpdate();
    }
    inst.__schedule = function () {
      if (queued || !mounted) return;
      queued = true;
      Promise.resolve().then(render);
    };
    render();
    window.addEventListener('pagehide', function () { if (inst.componentWillUnmount) inst.componentWillUnmount(); });
    return inst;
  };
})();
