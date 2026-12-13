import { createServer } from "node:http";
import { createHash, randomBytes, randomUUID } from "node:crypto";
import { mkdir, mkdtemp, open, readFile, rename, rm, stat, writeFile } from "node:fs/promises";
import { homedir, platform } from "node:os";
import { basename, isAbsolute, join } from "node:path";
import { fileURLToPath } from "node:url";
import { createInterface } from "node:readline";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";
import { DatabaseSync } from "node:sqlite";
import { accessSync, constants, createReadStream, createWriteStream, mkdirSync, readFileSync, readdirSync } from "node:fs";
import { execFile } from "node:child_process";
import { promisify } from "node:util";
//#region node_modules/zod/v4/core/util.js
function getEnumValues(entries) {
	const numericValues = Object.values(entries).filter((v) => typeof v === "number");
	return Object.entries(entries).filter(([k, _]) => numericValues.indexOf(+k) === -1).map(([_, v]) => v);
}
function joinValues(array, separator = "|") {
	return array.map((val) => stringifyPrimitive(val)).join(separator);
}
function jsonStringifyReplacer(_, value) {
	if (typeof value === "bigint") return value.toString();
	return value;
}
var Cached = class {
	constructor(getter) {
		this._getter = getter;
		this._value = void 0;
	}
	get value() {
		const getter = this._getter;
		if (getter !== void 0) {
			this._value = getter();
			this._getter = void 0;
		}
		return this._value;
	}
};
function cached(getter) {
	return new Cached(getter);
}
function nullish(input) {
	return input === null || input === void 0;
}
function cleanRegex(source) {
	const start = source.startsWith("^") ? 1 : 0;
	const end = source.endsWith("$") ? source.length - 1 : source.length;
	return source.slice(start, end);
}
function floatSafeRemainder(val, step) {
	const ratio = val / step;
	const roundedRatio = Math.round(ratio);
	const tolerance = 4 * Number.EPSILON * Math.max(Math.abs(ratio), 1);
	if (Math.abs(ratio - roundedRatio) < tolerance) return 0;
	return ratio - roundedRatio;
}
function assignProp(target, prop, value) {
	Object.defineProperty(target, prop, {
		value,
		writable: true,
		enumerable: true,
		configurable: true
	});
}
/**
* Whichever object a def's `shape` currently answers from: the one the caller passed until the first read, the frozen copy after it.
*
* Its keys and descriptors read without invoking anything, which is what lets a discriminated union check its discriminator, and the cycle walk read a shape, without resolving a getter that references the schema being constructed. A def that answers `shape` from an accessor of its own has none.
*/
function rawShape(def) {
	const desc = Object.getOwnPropertyDescriptor(def, "shape");
	return desc?.get ? desc.get.raw : desc?.value;
}
function sourceShape(schema) {
	return rawShape(schema._zod.def) ?? schema._zod.def.shape;
}
function deferProp(target, key, getter) {
	Object.defineProperty(target, key, {
		get() {
			const value = getter();
			assignProp(this, key, value);
			return value;
		},
		enumerable: true,
		configurable: true
	});
}
function putProp(target, key, value) {
	if (key in target) assignProp(target, key, value);
	else target[key] = value;
}
/**
* Copies `keys` of `source`'s shape onto `target`, each value passed through `wrap`.
*
* A key the source has resolved is copied through now, so the derived shape states it outright and nothing has to resolve it to learn what it holds. A key the source still defers stays deferred, and reads back through the source's own `shape`, so it resolves once and both shapes get that one schema.
*/
function mirrorShape(target, source, keys, wrap) {
	const raw = sourceShape(source);
	for (const key of keys) {
		const desc = Object.getOwnPropertyDescriptor(raw, key);
		if (!desc.enumerable) continue;
		if (desc.get) deferProp(target, key, () => {
			const value = source._zod.def.shape[key];
			return wrap ? wrap(value, key) : value;
		});
		else putProp(target, key, wrap ? wrap(desc.value, key) : desc.value);
	}
}
function mirrorProps(target, source) {
	for (const key of Reflect.ownKeys(source)) {
		const desc = Object.getOwnPropertyDescriptor(source, key);
		if (!desc.enumerable) continue;
		if (desc.get) deferProp(target, key, () => source[key]);
		else putProp(target, key, desc.value);
	}
}
function mergeDefs(...defs) {
	const mergedDescriptors = {};
	for (const def of defs) Object.assign(mergedDescriptors, Object.getOwnPropertyDescriptors(def));
	return Object.defineProperties({}, mergedDescriptors);
}
function esc(str) {
	return JSON.stringify(str);
}
function slugify(input) {
	return input.toLowerCase().trim().replace(/[^\w\s-]/g, "").replace(/[\s_-]+/g, "-").replace(/^-+|-+$/g, "");
}
var captureStackTrace = "captureStackTrace" in Error ? Error.captureStackTrace : (..._args) => {};
function isObject(data) {
	return typeof data === "object" && data !== null && !Array.isArray(data);
}
var allowsEval = /* @__PURE__ */ cached(() => {
	if (globalConfig.jitless) return false;
	if (typeof navigator !== "undefined" && navigator?.userAgent?.includes("Cloudflare")) return false;
	try {
		new Function("");
		return true;
	} catch (_) {
		return false;
	}
});
function isPlainObject(o) {
	if (isObject(o) === false) return false;
	const ctor = o.constructor;
	if (ctor === void 0) return true;
	if (typeof ctor !== "function") return true;
	const prot = ctor.prototype;
	if (isObject(prot) === false) return false;
	if (Object.prototype.hasOwnProperty.call(prot, "isPrototypeOf") === false) return false;
	return true;
}
function shallowClone(o) {
	if (isPlainObject(o)) return { ...o };
	if (Array.isArray(o)) return [...o];
	if (o instanceof Map) return new Map(o);
	if (o instanceof Set) return new Set(o);
	return o;
}
var propertyKeyTypes = /* @__PURE__ */ new Set([
	"string",
	"number",
	"symbol"
]);
function escapeRegex(str) {
	return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}
function clone(inst, def, params) {
	const cl = new inst._zod.constr(def ?? inst._zod.def);
	if (!def || params?.parent) cl._zod.parent = inst;
	return cl;
}
function normalizeParams(_params) {
	const params = _params;
	if (!params) return {};
	if (typeof params === "string") return { error: () => params };
	if (params?.message !== void 0) {
		if (params?.error !== void 0) throw new Error("Cannot specify both `message` and `error` params");
		params.error = params.message;
	}
	delete params.message;
	if (typeof params.error === "string") return {
		...params,
		error: () => params.error
	};
	return params;
}
function stringifyPrimitive(value) {
	if (typeof value === "bigint") return value.toString() + "n";
	if (typeof value === "string") return `"${value}"`;
	return `${value}`;
}
function optionalKeys(shape) {
	return Object.keys(shape).filter((k) => {
		return shape[k]._zod.optin !== void 0 && shape[k]._zod.optout === "optional";
	});
}
var NUMBER_FORMAT_RANGES = {
	safeint: [Number.MIN_SAFE_INTEGER, Number.MAX_SAFE_INTEGER],
	int32: [-2147483648, 2147483647],
	uint32: [0, 4294967295],
	float32: [-34028234663852886e22, 34028234663852886e22],
	float64: [-Number.MAX_VALUE, Number.MAX_VALUE]
};
var BIGINT_FORMAT_RANGES = {
	int64: [/* @__PURE__ */ BigInt("-9223372036854775808"), /* @__PURE__ */ BigInt("9223372036854775807")],
	uint64: [/* @__PURE__ */ BigInt(0), /* @__PURE__ */ BigInt("18446744073709551615")]
};
function pick(schema, mask) {
	const currDef = schema._zod.def;
	const checks = currDef.checks;
	if (checks && checks.length > 0) throw new Error(".pick() cannot be used on object schemas containing refinements");
	const newShape = {};
	mirrorShape(newShape, schema, maskedKeys(schema, mask));
	return clone(schema, mergeDefs(currDef, {
		shape: newShape,
		checks: []
	}));
}
function maskedKeys(schema, mask) {
	const raw = sourceShape(schema);
	const keys = [];
	for (const key of Reflect.ownKeys(mask)) {
		if (!Object.getOwnPropertyDescriptor(raw, key)?.enumerable) throw new Error(`Unrecognized key: "${String(key)}"`);
		if (mask[key]) keys.push(key);
	}
	return keys;
}
function omit(schema, mask) {
	const currDef = schema._zod.def;
	const checks = currDef.checks;
	if (checks && checks.length > 0) throw new Error(".omit() cannot be used on object schemas containing refinements");
	const omitted = new Set(maskedKeys(schema, mask));
	const newShape = {};
	mirrorShape(newShape, schema, Reflect.ownKeys(sourceShape(schema)).filter((key) => !omitted.has(key)));
	return clone(schema, mergeDefs(currDef, {
		shape: newShape,
		checks: []
	}));
}
function extend(schema, shape) {
	if (!isPlainObject(shape)) throw new Error("Invalid input to extend: expected a plain object");
	const checks = schema._zod.def.checks;
	if (checks && checks.length > 0) {
		const existingShape = sourceShape(schema);
		for (const key of Reflect.ownKeys(shape)) if (Object.getOwnPropertyDescriptor(existingShape, key) !== void 0) throw new Error("Cannot overwrite keys on object schemas containing refinements. Use `.safeExtend()` instead.");
	}
	return clone(schema, mergeDefs(schema._zod.def, { shape: extended(schema, shape) }));
}
function extended(schema, shape) {
	const newShape = {};
	mirrorShape(newShape, schema, Reflect.ownKeys(sourceShape(schema)));
	mirrorProps(newShape, shape);
	return newShape;
}
function safeExtend(schema, shape) {
	if (!isPlainObject(shape)) throw new Error("Invalid input to safeExtend: expected a plain object");
	return clone(schema, mergeDefs(schema._zod.def, { shape: extended(schema, shape) }));
}
function merge(a, b) {
	if (!b?._zod?.def) throw new Error("Invalid input to merge: expected an object schema. To merge a plain shape, use `.extend()`.");
	if (a._zod.def.checks?.length) throw new Error(".merge() cannot be used on object schemas containing refinements. Use .safeExtend() instead.");
	const newShape = {};
	mirrorShape(newShape, a, Reflect.ownKeys(sourceShape(a)));
	mirrorShape(newShape, b, Reflect.ownKeys(sourceShape(b)));
	return clone(a, mergeDefs(a._zod.def, {
		shape: newShape,
		get catchall() {
			return b._zod.def.catchall;
		},
		checks: b._zod.def.checks ?? []
	}));
}
function partial(Class, schema, mask, name = "partial") {
	const checks = schema._zod.def.checks;
	if (checks && checks.length > 0) throw new Error(`.${name}() cannot be used on object schemas containing refinements`);
	const selected = mask ? new Set(maskedKeys(schema, mask)) : void 0;
	const newShape = {};
	mirrorShape(newShape, schema, Reflect.ownKeys(sourceShape(schema)), Class && ((value, key) => selected && !selected.has(key) ? value : new Class({
		type: "optional",
		innerType: value
	})));
	return clone(schema, mergeDefs(schema._zod.def, {
		shape: newShape,
		checks: []
	}));
}
function required(Class, schema, mask) {
	const selected = mask ? new Set(maskedKeys(schema, mask)) : void 0;
	const newShape = {};
	mirrorShape(newShape, schema, Reflect.ownKeys(sourceShape(schema)), (value, key) => selected && !selected.has(key) ? value : new Class({
		type: "nonoptional",
		innerType: value
	}));
	return clone(schema, mergeDefs(schema._zod.def, { shape: newShape }));
}
function aborted(x, startIndex = 0) {
	if (x.aborted === true) return true;
	for (let i = startIndex; i < x.issues.length; i++) if (x.issues[i]?.continue !== true) return true;
	return false;
}
function explicitlyAborted(x, startIndex = 0) {
	if (x.aborted === true) return true;
	for (let i = startIndex; i < x.issues.length; i++) if (x.issues[i]?.continue === false) return true;
	return false;
}
function prefixIssues(path, issues) {
	return issues.map((iss) => {
		var _a;
		(_a = iss).path ?? (_a.path = []);
		iss.path.unshift(path);
		return iss;
	});
}
function unwrapMessage(message) {
	return typeof message === "string" ? message : message?.message;
}
/** The leading size checks of `defChecks` that set an upper bound, each paired with it. */
function sizeCaps(defChecks) {
	const caps = [];
	for (const ch of defChecks ?? []) {
		const d = ch._zod.def;
		if (!/_(length|size)$|_equals$/.test(d.check)) break;
		const max = d.maximum ?? d.length ?? d.size;
		if (max >= 0) caps.push([max, ch]);
	}
	return caps;
}
function attachSchema(issues, start, inst) {
	var _a;
	for (let i = start; i < issues.length; i++) (_a = issues[i]).schema ?? (_a.schema = inst);
}
function finalizeIssue(iss, ctx, config) {
	var _a;
	const traits = iss.inst?._zod?.traits;
	if (traits?.has("$ZodType")) if (traits.has("$ZodCheck")) (_a = iss).schema ?? (_a.schema = iss.inst);
	else iss.schema = iss.inst;
	const schemaError = iss.schema !== iss.inst ? iss.schema?._zod.def?.error : void 0;
	const message = iss.message ? iss.message : unwrapMessage(iss.inst?._zod.def?.error?.(iss)) ?? unwrapMessage(schemaError?.(iss)) ?? unwrapMessage(ctx?.error?.(iss)) ?? unwrapMessage(config.customError?.(iss)) ?? unwrapMessage(config.localeError?.(iss)) ?? "Invalid input";
	const full = {};
	for (const k of Object.keys(iss)) {
		if (k === "inst" || k === "schema" || k === "continue" || k === "input" || k === "__proto__") continue;
		full[k] = iss[k];
	}
	full.path ?? (full.path = []);
	full.message = message;
	if (ctx?.reportInput) full.input = iss.input;
	return full;
}
var highSurrogate = /[\uD800-\uDBFF]/;
function codePointLength(str) {
	const units = str.length;
	if (!highSurrogate.test(str)) return units;
	let count = units;
	for (let i = 0; i < units - 1; i++) if ((str.charCodeAt(i) & 64512) === 55296 && (str.charCodeAt(i + 1) & 64512) === 56320) {
		count--;
		i++;
	}
	return count;
}
function getLengthableOrigin(input) {
	if (Array.isArray(input)) return "array";
	if (typeof input === "string") return "string";
	return "unknown";
}
function parsedType(data) {
	const t = typeof data;
	switch (t) {
		case "number": return Number.isNaN(data) ? "nan" : "number";
		case "object": {
			if (data === null) return "null";
			if (Array.isArray(data)) return "array";
			const obj = data;
			if (obj && Object.getPrototypeOf(obj) !== Object.prototype && "constructor" in obj && obj.constructor) return obj.constructor.name;
		}
	}
	return t;
}
function issue(...args) {
	const [iss, input, inst] = args;
	if (typeof iss === "string") return {
		message: iss,
		code: "custom",
		input,
		inst
	};
	return { ...iss };
}
/**
* Installs a trait's members on its prototype. Each value builds that member for the instance on first read; the built value shadows the accessor as an own property, so a detached `const { parse } = schema` keeps working.
*
* Call this from a `proto` initializer, which runs once per prototype — never per instance.
*/
function members(proto, table) {
	for (const key in table) {
		const desc = Object.getOwnPropertyDescriptor(table, key);
		if (desc.get) Object.defineProperty(proto, key, {
			...desc,
			enumerable: false
		});
		else defineBound(proto, key, desc.value);
	}
}
/** Shadows a prototype member with an own value, so a getter that builds from the instance runs once. */
function own(inst, key, value, enumerable = true) {
	Object.defineProperty(inst, key, {
		configurable: true,
		writable: true,
		enumerable,
		value
	});
	return value;
}
/** Like {@link own}, for a member that was never an own data property and has to stay out of `Object.keys`. */
function hide(inst, key, value) {
	return own(inst, key, value, false);
}
/** Adds members a table derives from the instance: each builds on first read and shadows as own data, and assignment shadows the same way, as when these were own properties. */
function derived(computes, table) {
	for (const key in computes) {
		const compute = computes[key];
		Object.defineProperty(table, key, {
			configurable: true,
			enumerable: true,
			get() {
				return own(this, key, compute(this));
			},
			set(value) {
				own(this, key, value);
			}
		});
	}
	return table;
}
function defineBound(proto, key, fn) {
	Object.defineProperty(proto, key, {
		configurable: true,
		get() {
			return this == null ? fn : own(this, key, fn.bind(this));
		},
		set(value) {
			own(this, key, value);
		}
	});
}
/** Returns the prototype to install on, or `undefined` if this group is already installed on it. */
function claim(inst, sentinel) {
	const proto = Object.getPrototypeOf(inst);
	return sentinel in proto ? void 0 : proto;
}
var installing;
var broke = false;
var breaker = {
	configurable: true,
	get() {
		broke = true;
	}
};
/**
* Installs a lazily-derived internal on the `_zod` prototype of `inst`'s
* constructor, computed from the internals object itself and cached there on
* first read. One accessor per constructor rather than one per instance.
*/
function defineLazyInternal(inst, key, compute) {
	const proto = Object.getPrototypeOf(inst._zod);
	if (key in proto && installing !== inst._zod) {
		installing = void 0;
		return;
	}
	installing = inst._zod;
	Object.defineProperty(proto, key, {
		configurable: true,
		get() {
			Object.defineProperty(this, key, breaker);
			const outer = broke;
			broke = false;
			try {
				const value = compute(this);
				if (broke) delete this[key];
				else Object.defineProperty(this, key, {
					configurable: true,
					writable: true,
					value
				});
				broke = broke || outer;
				return value;
			} catch (err) {
				delete this[key];
				broke = broke || outer;
				throw err;
			}
		},
		set(value) {
			Object.defineProperty(this, key, {
				configurable: true,
				writable: true,
				value
			});
		}
	});
}
/**
* Installs `key` on `inst`'s prototype, computed by `make` on first read and cached there as an own
* data property. One accessor per constructor rather than one per instance, because an own accessor
* puts every instance after the first into v8 dictionary mode. The key doubles as the sentinel.
*/
function installLazyProp(inst, key, make, enumerable) {
	const proto = claim(inst, key);
	if (!proto) return;
	Object.defineProperty(proto, key, {
		configurable: true,
		get() {
			const desc = {
				configurable: true,
				writable: true,
				enumerable,
				value: void 0
			};
			Object.defineProperty(this, key, desc);
			desc.value = make(this);
			Object.defineProperty(this, key, desc);
			return desc.value;
		},
		set(value) {
			Object.defineProperty(this, key, {
				configurable: true,
				writable: true,
				enumerable,
				value
			});
		}
	});
}
/** Marks the thunk `_catch` synthesises for a constant catch value. `Function.length` cannot tell that thunk from a user callback — rest and defaulted parameters both report arity 0 — and a user callback reads `ctx.error`, whose issues only finalize correctly against the caller's per-parse error map. Provenance can say what arity cannot. A plain string key rather than `Symbol.for`, whose call at module scope no bundler can prove pure — the same shape that anchored `urlCanParse` into every build. */
var CONSTANT_CATCH = "~constantCatch";
/** Wraps a constant catch value in a thunk tagged with {@link CONSTANT_CATCH}. */
function constantCatch(value) {
	const fn = () => value;
	fn[CONSTANT_CATCH] = true;
	return fn;
}
//#endregion
//#region node_modules/zod/v4/core/core.js
var _a$1;
var _zodDesc = {
	value: void 0,
	enumerable: false
};
var _E = "captureStackTrace" in Error ? Error : null;
function newError(Definition) {
	const E = _E;
	if (E) {
		const saved = E.stackTraceLimit;
		if (typeof saved === "number") {
			try {
				E.stackTraceLimit = 0;
			} catch {
				_E = null;
				return new Definition();
			}
			try {
				return new Definition();
			} finally {
				E.stackTraceLimit = saved;
			}
		}
	}
	return new Definition();
}
function $constructor(name, initializer, proto, params) {
	const zodProto = {};
	function Internals(def) {
		this.def = def;
		this.constr = _;
		this.traits = /* @__PURE__ */ new Set();
	}
	Internals.prototype = zodProto;
	const protoMembers = proto;
	const initialized = protoMembers && /* @__PURE__ */ new WeakSet();
	function init(inst, def) {
		if (!inst._zod) {
			_zodDesc.value = new Internals(def);
			try {
				Object.defineProperty(inst, "_zod", _zodDesc);
			} finally {
				_zodDesc.value = void 0;
			}
		} else if (inst._zod.traits.has(name)) return;
		inst._zod.traits.add(name);
		initializer(inst, def);
		if (initialized) {
			const own = Object.getPrototypeOf(inst);
			const ctorProto = inst._zod.constr.prototype;
			let up = own;
			while (up && up !== ctorProto) up = Object.getPrototypeOf(up);
			const target = up ?? own;
			if (!initialized.has(target)) {
				initialized.add(target);
				members(target, protoMembers);
			}
		}
		const proto = _.prototype;
		for (const k in proto) {
			if (!Object.prototype.hasOwnProperty.call(proto, k)) continue;
			if (!(k in inst)) inst[k] = proto[k].bind(inst);
		}
	}
	const Parent = params?.Parent ?? Object;
	class Definition extends Parent {}
	Object.defineProperty(Definition, "name", { value: name });
	function _(def) {
		const inst = params?.Parent ? newError(Definition) : this;
		init(inst, def);
		const deferred = inst._zod.deferred;
		if (deferred) {
			for (const fn of deferred) fn();
			inst._zod.deferred = void 0;
		}
		const pp = globalThis.__zod_globalConfig?.postProcessor;
		if (pp) pp(inst);
		return inst;
	}
	Object.defineProperty(_, "init", { value: init });
	Object.defineProperty(_, Symbol.hasInstance, { value: (inst) => {
		if (params?.Parent && inst instanceof params.Parent) return true;
		return inst?._zod?.traits?.has(name);
	} });
	Object.defineProperty(_, "name", { value: name });
	return _;
}
var $ZodAsyncError = class extends Error {
	constructor() {
		super(`Encountered Promise during synchronous parse. Use .parseAsync() instead.`);
	}
};
var $ZodEncodeError = class extends Error {
	constructor(name) {
		super(`Encountered unidirectional transform during encode: ${name}`);
		this.name = "ZodEncodeError";
	}
};
(_a$1 = globalThis).__zod_globalConfig ?? (_a$1.__zod_globalConfig = {});
var globalConfig = globalThis.__zod_globalConfig;
function config(newConfig) {
	if (newConfig) Object.assign(globalConfig, newConfig);
	return globalConfig;
}
//#endregion
//#region node_modules/zod/v4/core/errors.js
function _getMessage() {
	const internals = this._zod;
	internals.message ?? (internals.message = JSON.stringify(internals.def, jsonStringifyReplacer, 2));
	return internals.message;
}
function _setMessage(value) {
	this._zod.message = value;
}
var _messageDesc = {
	get: _getMessage,
	set: _setMessage,
	enumerable: true,
	configurable: true
};
var _issuesDesc = {
	value: void 0,
	enumerable: false
};
var _installedToString = /* @__PURE__ */ new WeakSet([Object.prototype, Error.prototype]);
var initializer$1 = (inst, def) => {
	inst.name = "$ZodError";
	_issuesDesc.value = def;
	Object.defineProperty(inst, "issues", _issuesDesc);
	_issuesDesc.value = void 0;
	Object.defineProperty(inst, "message", _messageDesc);
	const proto = Object.getPrototypeOf(inst);
	if (!_installedToString.has(proto)) {
		_installedToString.add(proto);
		Object.defineProperty(proto, "toString", {
			configurable: true,
			enumerable: false,
			get() {
				const value = () => this.message;
				Object.defineProperty(this, "toString", {
					value,
					configurable: true,
					writable: true
				});
				return value;
			},
			set(value) {
				Object.defineProperty(this, "toString", {
					value,
					configurable: true,
					writable: true
				});
			}
		});
	}
};
var $ZodError = $constructor("$ZodError", initializer$1);
$constructor("$ZodError", initializer$1, void 0, { Parent: Error });
/** Get-or-create `obj[key]` as an own data property. A path segment naming an inherited member
* ("toString", "constructor") would otherwise read through to the prototype, and assigning
* "__proto__" would hit the setter instead of creating a key. */
function node(obj, key, make) {
	if (!Object.prototype.hasOwnProperty.call(obj, key)) if (key === "__proto__") Object.defineProperty(obj, key, {
		value: make(),
		writable: true,
		enumerable: true,
		configurable: true
	});
	else obj[key] = make();
	return obj[key];
}
function flattenError(error, mapper = (issue) => issue.message) {
	const fieldErrors = {};
	const formErrors = [];
	for (const sub of error.issues) if (sub.path.length > 0) node(fieldErrors, sub.path[0], () => []).push(mapper(sub));
	else formErrors.push(mapper(sub));
	return {
		formErrors,
		fieldErrors
	};
}
function formatError(error, mapper = (issue) => issue.message) {
	const fieldErrors = { _errors: [] };
	const processError = (error, path = []) => {
		for (const issue of error.issues) if (issue.code === "invalid_union" && issue.errors.length) issue.errors.map((issues) => processError({ issues }, [...path, ...issue.path]));
		else if (issue.code === "invalid_key") processError({ issues: issue.issues }, [...path, ...issue.path]);
		else if (issue.code === "invalid_element") processError({ issues: issue.issues }, [...path, ...issue.path]);
		else {
			const fullpath = [...path, ...issue.path];
			if (fullpath.length === 0) fieldErrors._errors.push(mapper(issue));
			else {
				let curr = fieldErrors;
				let i = 0;
				while (i < fullpath.length) {
					const el = fullpath[i];
					const terminal = i === fullpath.length - 1;
					if (el === "_errors") {
						if (terminal) curr._errors.push(mapper(issue));
						i++;
						continue;
					}
					if (!Object.prototype.hasOwnProperty.call(curr, el)) Object.defineProperty(curr, el, {
						value: { _errors: [] },
						enumerable: true,
						writable: true,
						configurable: true
					});
					const node = curr[el];
					if (terminal) node._errors.push(mapper(issue));
					curr = node;
					i++;
				}
			}
		}
	};
	processError(error);
	return fieldErrors;
}
//#endregion
//#region node_modules/zod/v4/core/parse.js
function finalizeParams(callee, params) {
	return {
		callee: params?.callee ?? callee,
		Err: params?.Err
	};
}
var _parse = (_Err) => {
	const fn = (schema, value, _ctx, _params) => {
		const ctx = _ctx ? {
			..._ctx,
			async: false
		} : { async: false };
		const result = schema._zod.run({
			value,
			issues: []
		}, ctx);
		if (result instanceof Promise) throw new $ZodAsyncError();
		if (result.issues.length) {
			const e = new (_params?.Err ?? _Err)(result.issues.map((iss) => finalizeIssue(iss, ctx, config())));
			captureStackTrace(e, _params?.callee ?? fn);
			throw e;
		}
		return result.value;
	};
	return fn;
};
var _parseAsync = (_Err) => {
	const fn = async (schema, value, _ctx, params) => {
		const ctx = _ctx ? {
			..._ctx,
			async: true
		} : { async: true };
		let result = schema._zod.run({
			value,
			issues: []
		}, ctx);
		if (result instanceof Promise) result = await result;
		if (result.issues.length) {
			const e = new (params?.Err ?? _Err)(result.issues.map((iss) => finalizeIssue(iss, ctx, config())));
			captureStackTrace(e, params?.callee ?? fn);
			throw e;
		}
		return result.value;
	};
	return fn;
};
var _safeParse = (_Err) => (schema, value, _ctx) => {
	const ctx = _ctx ? {
		..._ctx,
		async: false
	} : { async: false };
	const result = schema._zod.run({
		value,
		issues: []
	}, ctx);
	if (result instanceof Promise) throw new $ZodAsyncError();
	return result.issues.length ? failure(_Err, result.issues, ctx) : {
		success: true,
		data: result.value
	};
};
function failure(Err, issues, ctx) {
	let error;
	return {
		success: false,
		get error() {
			if (!error) {
				error = new Err(issues.map((iss) => finalizeIssue(iss, ctx, config())));
				issues = void 0;
				ctx = void 0;
			}
			return error;
		},
		set error(e) {
			error = e;
			issues = void 0;
			ctx = void 0;
		}
	};
}
var _safeParseAsync = (_Err) => async (schema, value, _ctx) => {
	const ctx = _ctx ? {
		..._ctx,
		async: true
	} : { async: true };
	let result = schema._zod.run({
		value,
		issues: []
	}, ctx);
	if (result instanceof Promise) result = await result;
	return result.issues.length ? failure(_Err, result.issues, ctx) : {
		success: true,
		data: result.value
	};
};
var COMPILE_INVALID = /* @__PURE__ */ Symbol.for("zod.compile.invalid");
var COMPILE_FALLBACK = /* @__PURE__ */ Symbol.for("zod.compile.fallback");
var validate = ((schema, value, _ctx) => {
	const validator = schema._zod.bag.validator;
	if (validator !== void 0) {
		if (validator(value) !== COMPILE_INVALID) return true;
		if (validator.definite === true && _ctx === void 0) return false;
	}
	return validateFallback(schema, value, _ctx);
});
function validateFallback(schema, value, _ctx) {
	const ctx = _ctx ? {
		..._ctx,
		async: false,
		abortEarly: true
	} : {
		async: false,
		abortEarly: true
	};
	const fallbackRun = schema._zod.bag.fallbackRun;
	let result;
	if (fallbackRun) {
		ctx[COMPILE_FALLBACK] = true;
		result = fallbackRun({
			value,
			issues: []
		}, ctx);
	} else result = schema._zod.run({
		value,
		issues: []
	}, ctx);
	if (result instanceof Promise) throw new $ZodAsyncError();
	return result.issues.length === 0;
}
var validateAsync$1 = async (schema, value, _ctx) => {
	const ctx = _ctx ? {
		..._ctx,
		async: true,
		abortEarly: true
	} : {
		async: true,
		abortEarly: true
	};
	let result = schema._zod.run({
		value,
		issues: []
	}, ctx);
	if (result instanceof Promise) result = await result;
	return result.issues.length === 0;
};
var _encode = (_Err) => {
	const parse = _parse(_Err);
	const fn = (schema, value, _ctx, _params) => {
		return parse(schema, value, _ctx ? {
			..._ctx,
			direction: "backward"
		} : { direction: "backward" }, finalizeParams(fn, _params));
	};
	return fn;
};
var _decode = (_Err) => {
	const parse = _parse(_Err);
	const fn = (schema, value, _ctx, _params) => {
		return parse(schema, value, _ctx, finalizeParams(fn, _params));
	};
	return fn;
};
var _encodeAsync = (_Err) => {
	const parseAsync = _parseAsync(_Err);
	const fn = async (schema, value, _ctx, _params) => {
		return await parseAsync(schema, value, _ctx ? {
			..._ctx,
			direction: "backward"
		} : { direction: "backward" }, finalizeParams(fn, _params));
	};
	return fn;
};
var _decodeAsync = (_Err) => {
	const parseAsync = _parseAsync(_Err);
	const fn = async (schema, value, _ctx, _params) => {
		return await parseAsync(schema, value, _ctx, finalizeParams(fn, _params));
	};
	return fn;
};
var _safeEncode = (_Err) => (schema, value, _ctx) => {
	const ctx = _ctx ? {
		..._ctx,
		direction: "backward"
	} : { direction: "backward" };
	return _safeParse(_Err)(schema, value, ctx);
};
var _safeDecode = (_Err) => (schema, value, _ctx) => {
	return _safeParse(_Err)(schema, value, _ctx);
};
var _safeEncodeAsync = (_Err) => async (schema, value, _ctx) => {
	const ctx = _ctx ? {
		..._ctx,
		direction: "backward"
	} : { direction: "backward" };
	return _safeParseAsync(_Err)(schema, value, ctx);
};
var _safeDecodeAsync = (_Err) => async (schema, value, _ctx) => {
	return _safeParseAsync(_Err)(schema, value, _ctx);
};
//#endregion
//#region node_modules/zod/v4/core/regexes.js
/**
* @deprecated CUID v1 is deprecated by its authors due to information leakage
* (timestamps embedded in the id). Use {@link cuid2} instead.
* See https://github.com/paralleldrive/cuid.
*/
var cuid = /^[cC][0-9a-z]{6,}$/;
var cuid2 = /^[0-9a-z]+$/;
var ulid = /^[0-7][0-9A-HJKMNP-TV-Za-hjkmnp-tv-z]{25}$/;
var xid = /^[0-9a-vA-V]{20}$/;
var ksuid = /^[A-Za-z0-9]{27}$/;
var nanoid = /^[a-zA-Z0-9_-]{21}$/;
function nanoidOfLength(length) {
	return new RegExp(`^[a-zA-Z0-9_-]{${length}}$`);
}
/** ISO 8601-1 duration regex. Does not support the 8601-2 extensions like negative durations or fractional/negative components. */
var duration = /^P(?:(\d+W)|(?!.*W)(?=\d|T\d)(\d+Y)?(\d+M)?(\d+D)?(T(?=\d)(\d+H)?(\d+M)?(\d+([.,]\d+)?S)?)?)$/;
/** A regex for any UUID-like identifier: 8-4-4-4-12 hex pattern */
var guid = /^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12})$/;
/** Returns a regex for validating an RFC 9562/4122 UUID.
*
* @param version Optionally specify a version 1-8. If no version is specified, all versions are supported. */
var uuid = (version) => {
	if (!version) return /^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[1-8][0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12}|00000000-0000-0000-0000-000000000000|ffffffff-ffff-ffff-ffff-ffffffffffff)$/;
	return new RegExp(`^([0-9a-fA-F]{8}-[0-9a-fA-F]{4}-${version}[0-9a-fA-F]{3}-[89abAB][0-9a-fA-F]{3}-[0-9a-fA-F]{12})$`);
};
/** Practical email validation */
var email = /^(?:[A-Za-z0-9_'+\-]+\.)*[A-Za-z0-9_'+\-]*[A-Za-z0-9_+-]@(?:[A-Za-z0-9][A-Za-z0-9\-]*\.)+[A-Za-z]{2,}$/;
var _emoji$1 = `^(?=[\\s\\S]*[\\p{Extended_Pictographic}\\p{Regional_Indicator}\\u20E3])[\\p{Extended_Pictographic}\\p{Emoji_Component}]+$`;
function emoji() {
	return new RegExp(_emoji$1, "u");
}
var ipv4 = /^(?:(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(?:25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])$/;
var ipv6 = /^(([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:))$/;
var cidrv4 = /^((25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\.){3}(25[0-5]|2[0-4][0-9]|1[0-9][0-9]|[1-9][0-9]|[0-9])\/([0-9]|[1-2][0-9]|3[0-2])$/;
var cidrv6 = /^(([0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,7}:|([0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{1,4}|([0-9a-fA-F]{1,4}:){1,5}(:[0-9a-fA-F]{1,4}){1,2}|([0-9a-fA-F]{1,4}:){1,4}(:[0-9a-fA-F]{1,4}){1,3}|([0-9a-fA-F]{1,4}:){1,3}(:[0-9a-fA-F]{1,4}){1,4}|([0-9a-fA-F]{1,4}:){1,2}(:[0-9a-fA-F]{1,4}){1,5}|[0-9a-fA-F]{1,4}:((:[0-9a-fA-F]{1,4}){1,6})|:((:[0-9a-fA-F]{1,4}){1,7}|:))\/(12[0-8]|1[01][0-9]|[1-9]?[0-9])$/;
var base64 = /^$|^(?:[0-9a-zA-Z+/]{4})*(?:(?:[0-9a-zA-Z+/]{2}==)|(?:[0-9a-zA-Z+/]{3}=))?$/;
var base64url = /^(?:[A-Za-z0-9_-]{4})*(?:[A-Za-z0-9_-]{2,3})?$/;
var httpProtocol = /^https?$/;
var e164 = /^\+[1-9]\d{6,14}$/;
var dateSource = `(?:(?:\\d\\d[2468][048]|\\d\\d[13579][26]|\\d\\d0[48]|[02468][048]00|[13579][26]00)-02-29|\\d{4}-(?:(?:0[13578]|1[02])-(?:0[1-9]|[12]\\d|3[01])|(?:0[469]|11)-(?:0[1-9]|[12]\\d|30)|(?:02)-(?:0[1-9]|1\\d|2[0-8])))`;
/** Anchors a pattern source. The interpolation lives here rather than at the call site because
* esbuild will not drop a `@__PURE__` call whose own argument interpolates a variable, but it
* will drop `anchor(dateSource)`. Keeping it inline pinned `date` into every bundle. */
function anchor(source) {
	return new RegExp(`^${source}$`);
}
var date = /* @__PURE__ */ anchor(dateSource);
function timeSource(args) {
	const hhmm = `(?:[01]\\d|2[0-3]):[0-5]\\d`;
	return typeof args.precision === "number" ? args.precision === -1 ? `${hhmm}` : args.precision === 0 ? `${hhmm}:[0-5]\\d` : `${hhmm}:[0-5]\\d\\.\\d{${args.precision}}` : args.seconds ? `${hhmm}:[0-5]\\d(?:\\.\\d+)?` : `${hhmm}(?::[0-5]\\d(?:\\.\\d+)?)?`;
}
function time(args) {
	return new RegExp(`^${timeSource(args)}$`);
}
function datetime(args) {
	const opts = ["Z"];
	if (args.offset) opts.push(`([+-](?:[01]\\d|2[0-3]):[0-5]\\d)`);
	const qualified = `${timeSource({
		precision: args.precision,
		seconds: true
	})}(?:${opts.join("|")})`;
	const timeRegex = args.local ? `${qualified}|${timeSource({ precision: args.precision })}` : qualified;
	return new RegExp(`^${dateSource}T(?:${timeRegex})$`);
}
var anyString = /^[\s\S]{0,}$/;
var integer = /^-?\d+$/;
var number$1 = /^-?\d+(?:\.\d+)?$/;
var boolean$1 = /^(?:true|false)$/i;
var lowercase = /^[^A-Z]*$/;
var uppercase = /^[^a-z]*$/;
//#endregion
//#region node_modules/zod/v4/core/checks.js
var $ZodCheck = /* @__PURE__ */ $constructor("$ZodCheck", (inst, def) => {
	var _a;
	inst._zod ?? (inst._zod = {});
	inst._zod.def = def;
	(_a = inst._zod).onattach ?? (_a.onattach = []);
});
/** Default `when` for length-based checks: run only on non-nullish values with a `length`. */
var _whenHasLength = (payload) => {
	const val = payload.value;
	return !nullish(val) && val.length !== void 0;
};
var numericOriginMap = {
	number: "number",
	bigint: "bigint",
	object: "date"
};
var $ZodCheckLessThan = /* @__PURE__ */ $constructor("$ZodCheckLessThan", (inst, def) => {
	$ZodCheck.init(inst, def);
	const origin = numericOriginMap[typeof def.value];
	inst._zod.check = (payload) => {
		if (def.inclusive ? payload.value <= def.value : payload.value < def.value) return;
		payload.issues.push({
			origin: numericOriginMap[typeof payload.value] ?? origin,
			code: "too_big",
			maximum: typeof def.value === "object" ? def.value.getTime() : def.value,
			input: payload.value,
			inclusive: def.inclusive,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckGreaterThan = /* @__PURE__ */ $constructor("$ZodCheckGreaterThan", (inst, def) => {
	$ZodCheck.init(inst, def);
	const origin = numericOriginMap[typeof def.value];
	inst._zod.check = (payload) => {
		if (def.inclusive ? payload.value >= def.value : payload.value > def.value) return;
		payload.issues.push({
			origin: numericOriginMap[typeof payload.value] ?? origin,
			code: "too_small",
			minimum: typeof def.value === "object" ? def.value.getTime() : def.value,
			input: payload.value,
			inclusive: def.inclusive,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckMultipleOf = /* @__PURE__ */ $constructor("$ZodCheckMultipleOf", (inst, def) => {
	$ZodCheck.init(inst, def);
	inst._zod.check = (payload) => {
		if (typeof payload.value !== typeof def.value) throw new Error("Cannot mix number and bigint in multiple_of check.");
		if (typeof payload.value === "bigint" ? def.value !== BigInt(0) && payload.value % def.value === BigInt(0) : floatSafeRemainder(payload.value, def.value) === 0) return;
		payload.issues.push({
			origin: typeof payload.value,
			code: "not_multiple_of",
			divisor: def.value,
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckNumberFormat = /* @__PURE__ */ $constructor("$ZodCheckNumberFormat", (inst, def) => {
	$ZodCheck.init(inst, def);
	def.format = def.format || "float64";
	const isInt = def.format?.includes("int");
	const origin = isInt ? "int" : "number";
	const [minimum, maximum] = NUMBER_FORMAT_RANGES[def.format];
	inst._zod.check = (payload) => {
		const input = payload.value;
		if (isInt) {
			if (!Number.isInteger(input)) {
				payload.issues.push({
					expected: origin,
					format: def.format,
					code: "invalid_type",
					continue: false,
					input,
					inst
				});
				return;
			}
			if (!Number.isSafeInteger(input)) {
				if (input > 0) payload.issues.push({
					input,
					code: "too_big",
					maximum: Number.MAX_SAFE_INTEGER,
					note: "Integers must be within the safe integer range.",
					inst,
					origin,
					inclusive: true,
					continue: !def.abort
				});
				else payload.issues.push({
					input,
					code: "too_small",
					minimum: Number.MIN_SAFE_INTEGER,
					note: "Integers must be within the safe integer range.",
					inst,
					origin,
					inclusive: true,
					continue: !def.abort
				});
				return;
			}
		}
		if (input < minimum) payload.issues.push({
			origin: "number",
			input,
			code: "too_small",
			minimum,
			inclusive: true,
			inst,
			continue: !def.abort
		});
		if (input > maximum) payload.issues.push({
			origin: "number",
			input,
			code: "too_big",
			maximum,
			inclusive: true,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckMaxLength = /* @__PURE__ */ $constructor("$ZodCheckMaxLength", (inst, def) => {
	var _a;
	$ZodCheck.init(inst, def);
	(_a = inst._zod.def).when ?? (_a.when = _whenHasLength);
	inst._zod.check = (payload) => {
		const input = payload.value;
		const units = input.length;
		if ((typeof input === "string" && units > def.maximum ? codePointLength(input) : units) <= def.maximum) return;
		const origin = getLengthableOrigin(input);
		payload.issues.push({
			origin,
			code: "too_big",
			maximum: def.maximum,
			inclusive: true,
			input,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckMinLength = /* @__PURE__ */ $constructor("$ZodCheckMinLength", (inst, def) => {
	var _a;
	$ZodCheck.init(inst, def);
	(_a = inst._zod.def).when ?? (_a.when = _whenHasLength);
	inst._zod.check = (payload) => {
		const input = payload.value;
		const units = input.length;
		if ((typeof input === "string" && units >= def.minimum && units < def.minimum * 2 ? codePointLength(input) : units) >= def.minimum) return;
		const origin = getLengthableOrigin(input);
		payload.issues.push({
			origin,
			code: "too_small",
			minimum: def.minimum,
			inclusive: true,
			input,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckLengthEquals = /* @__PURE__ */ $constructor("$ZodCheckLengthEquals", (inst, def) => {
	var _a;
	$ZodCheck.init(inst, def);
	(_a = inst._zod.def).when ?? (_a.when = _whenHasLength);
	inst._zod.check = (payload) => {
		const input = payload.value;
		const units = input.length;
		const length = typeof input === "string" && units >= def.length && units <= def.length * 2 ? codePointLength(input) : units;
		if (length === def.length) return;
		const origin = getLengthableOrigin(input);
		const tooBig = length > def.length;
		payload.issues.push({
			origin,
			...tooBig ? {
				code: "too_big",
				maximum: def.length
			} : {
				code: "too_small",
				minimum: def.length
			},
			inclusive: true,
			exact: true,
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckStringFormat = /* @__PURE__ */ $constructor("$ZodCheckStringFormat", (inst, def) => {
	var _a, _b;
	$ZodCheck.init(inst, def);
	if (def.pattern) (_a = inst._zod).check ?? (_a.check = (payload) => {
		def.pattern.lastIndex = 0;
		if (def.pattern.test(payload.value)) return;
		payload.issues.push({
			origin: "string",
			code: "invalid_format",
			format: def.format,
			input: payload.value,
			...def.pattern ? { pattern: def.pattern.toString() } : {},
			inst,
			continue: !def.abort
		});
	});
	else (_b = inst._zod).check ?? (_b.check = () => {});
});
var $ZodCheckRegex = /* @__PURE__ */ $constructor("$ZodCheckRegex", (inst, def) => {
	$ZodCheckStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		def.pattern.lastIndex = 0;
		if (def.pattern.test(payload.value)) return;
		payload.issues.push({
			origin: "string",
			code: "invalid_format",
			format: "regex",
			input: payload.value,
			pattern: def.pattern.toString(),
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckLowerCase = /* @__PURE__ */ $constructor("$ZodCheckLowerCase", (inst, def) => {
	def.pattern ?? (def.pattern = lowercase);
	$ZodCheckStringFormat.init(inst, def);
});
var $ZodCheckUpperCase = /* @__PURE__ */ $constructor("$ZodCheckUpperCase", (inst, def) => {
	def.pattern ?? (def.pattern = uppercase);
	$ZodCheckStringFormat.init(inst, def);
});
var $ZodCheckIncludes = /* @__PURE__ */ $constructor("$ZodCheckIncludes", (inst, def) => {
	$ZodCheck.init(inst, def);
	const escapedRegex = escapeRegex(def.includes);
	def.pattern = new RegExp(typeof def.position === "number" ? `^.{${def.position},}${escapedRegex}` : escapedRegex);
	inst._zod.check = (payload) => {
		if (payload.value.includes(def.includes, def.position)) return;
		payload.issues.push({
			origin: "string",
			code: "invalid_format",
			format: "includes",
			includes: def.includes,
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckStartsWith = /* @__PURE__ */ $constructor("$ZodCheckStartsWith", (inst, def) => {
	$ZodCheck.init(inst, def);
	const pattern = new RegExp(`^${escapeRegex(def.prefix)}.*`);
	def.pattern ?? (def.pattern = pattern);
	inst._zod.check = (payload) => {
		if (payload.value.startsWith(def.prefix)) return;
		payload.issues.push({
			origin: "string",
			code: "invalid_format",
			format: "starts_with",
			prefix: def.prefix,
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckEndsWith = /* @__PURE__ */ $constructor("$ZodCheckEndsWith", (inst, def) => {
	$ZodCheck.init(inst, def);
	const pattern = new RegExp(`.*${escapeRegex(def.suffix)}$`);
	def.pattern ?? (def.pattern = pattern);
	inst._zod.check = (payload) => {
		if (payload.value.endsWith(def.suffix)) return;
		payload.issues.push({
			origin: "string",
			code: "invalid_format",
			format: "ends_with",
			suffix: def.suffix,
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCheckOverwrite = /* @__PURE__ */ $constructor("$ZodCheckOverwrite", (inst, def) => {
	$ZodCheck.init(inst, def);
	inst._zod.check = (payload) => {
		payload.value = def.tx(payload.value);
	};
});
//#endregion
//#region node_modules/zod/v4/core/doc.js
var Doc = class {
	constructor(args = [], closed = {}) {
		this.content = [];
		this.indent = 0;
		this.args = args;
		this.closed = closed;
	}
	indented(fn) {
		this.indent += 1;
		try {
			fn(this);
		} finally {
			this.indent -= 1;
		}
	}
	write(arg) {
		if (typeof arg === "function") {
			arg(this, { execution: "sync" });
			arg(this, { execution: "async" });
			return;
		}
		const lines = arg.split("\n").filter((x) => x);
		const minIndent = Math.min(...lines.map((x) => x.length - x.trimStart().length));
		const dedented = lines.map((x) => x.slice(minIndent)).map((x) => " ".repeat(this.indent * 2) + x);
		for (const line of dedented) this.content.push(line);
	}
	compile() {
		const F = Function;
		const content = this?.content ?? [``];
		return new F(...Object.keys(this.closed), `return function (${this.args.join(", ")}) {\n${content.join("\n")}\n};`)(...Object.values(this.closed));
	}
};
//#endregion
//#region node_modules/zod/v4/core/versions.js
var version = {
	major: 4,
	minor: 6,
	patch: 7
};
//#endregion
//#region node_modules/zod/v4/core/schemas.js
var $ZodType = /* @__PURE__ */ $constructor("$ZodType", (inst, def) => {
	var _a;
	inst ?? (inst = {});
	inst._zod.def = def;
	inst._zod.bag = inst._zod.bag || {};
	inst._zod.version = version;
	const defChecks = inst._zod.def.checks;
	const checks = inst._zod.traits.has("$ZodCheck") ? [inst, ...defChecks ?? []] : defChecks?.length ? [...defChecks] : [];
	for (const ch of checks) for (const fn of ch._zod.onattach) fn(inst);
	if (checks.length === 0) {
		(_a = inst._zod).deferred ?? (_a.deferred = []);
		inst._zod.deferred?.push(() => {
			inst._zod.run = inst._zod.parse;
		});
	} else {
		const runChecks = (payload, checks, ctx) => {
			if (payload.memo) return payload;
			let isAborted = aborted(payload);
			let asyncResult;
			for (const ch of checks) {
				if (ch._zod.def.when) {
					if (explicitlyAborted(payload)) continue;
					if (!ch._zod.def.when(payload)) continue;
				} else if (isAborted) continue;
				const currLen = payload.issues.length;
				const _ = ch._zod.check(payload);
				if (_ instanceof Promise && ctx?.async === false) throw new $ZodAsyncError();
				if (asyncResult || _ instanceof Promise) asyncResult = (asyncResult ?? Promise.resolve()).then(async () => {
					await _;
					if (payload.issues.length === currLen) return;
					attachSchema(payload.issues, currLen, inst);
					if (!isAborted) isAborted = aborted(payload, currLen);
				});
				else {
					if (payload.issues.length === currLen) continue;
					attachSchema(payload.issues, currLen, inst);
					if (!isAborted) isAborted = aborted(payload, currLen);
				}
			}
			if (asyncResult) return asyncResult.then(() => {
				return payload;
			});
			return payload;
		};
		const handleCanaryResult = (canary, payload, ctx) => {
			if (aborted(canary)) {
				canary.aborted = true;
				return canary;
			}
			const checkResult = runChecks(payload, checks, ctx);
			if (checkResult instanceof Promise) {
				if (ctx.async === false) throw new $ZodAsyncError();
				return checkResult.then((checkResult) => inst._zod.parse(checkResult, ctx));
			}
			return inst._zod.parse(checkResult, ctx);
		};
		inst._zod.run = (payload, ctx) => {
			if (ctx.skipChecks) return inst._zod.parse(payload, ctx);
			if (ctx.direction === "backward") {
				const canary = inst._zod.parse({
					value: payload.value,
					issues: []
				}, {
					...ctx,
					skipChecks: true
				});
				if (canary instanceof Promise) return canary.then((canary) => {
					return handleCanaryResult(canary, payload, ctx);
				});
				return handleCanaryResult(canary, payload, ctx);
			}
			const result = inst._zod.parse(payload, ctx);
			if (result instanceof Promise) {
				if (ctx.async === false) throw new $ZodAsyncError();
				return result.then((result) => runChecks(result, checks, ctx));
			}
			return runChecks(result, checks, ctx);
		};
	}
}, {
	get "~standard"() {
		return hide(this, "~standard", standardProps(this));
	},
	set "~standard"(value) {
		own(this, "~standard", value);
	}
});
/** The Standard Schema surface for `inst`. Shared so wrappers can extend it without forcing it. */
var toStandardResult = (r, ctx) => r.issues.length ? { issues: r.issues.map((iss) => finalizeIssue(iss, ctx, config())) } : { value: r.value };
async function validateAsync(inst, value) {
	const ctx = { async: true };
	return toStandardResult(await inst._zod.run({
		value,
		issues: []
	}, ctx), ctx);
}
function standardProps(inst) {
	return {
		validate: (value) => {
			const ctx = { async: false };
			try {
				const r = inst._zod.run({
					value,
					issues: []
				}, ctx);
				if (!(r instanceof Promise)) return toStandardResult(r, ctx);
			} catch (_) {}
			return validateAsync(inst, value);
		},
		vendor: "zod",
		version: 1
	};
}
var $ZodString = /* @__PURE__ */ $constructor("$ZodString", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.pattern = def.pattern ?? anyString;
	inst._zod.parse = (payload, _) => {
		if (def.coerce) try {
			payload.value = String(payload.value);
		} catch (_) {}
		if (typeof payload.value === "string") return payload;
		payload.issues.push({
			expected: "string",
			code: "invalid_type",
			input: payload.value,
			inst
		});
		return payload;
	};
});
var $ZodStringFormat = /* @__PURE__ */ $constructor("$ZodStringFormat", (inst, def) => {
	$ZodCheckStringFormat.init(inst, def);
	$ZodString.init(inst, def);
});
var $ZodGUID = /* @__PURE__ */ $constructor("$ZodGUID", (inst, def) => {
	def.pattern ?? (def.pattern = guid);
	$ZodStringFormat.init(inst, def);
});
var $ZodUUID = /* @__PURE__ */ $constructor("$ZodUUID", (inst, def) => {
	if (def.version) {
		const v = {
			v1: 1,
			v2: 2,
			v3: 3,
			v4: 4,
			v5: 5,
			v6: 6,
			v7: 7,
			v8: 8
		}[def.version];
		if (v === void 0) throw new Error(`Invalid UUID version: "${def.version}"`);
		def.pattern ?? (def.pattern = uuid(v));
	} else def.pattern ?? (def.pattern = uuid());
	$ZodStringFormat.init(inst, def);
});
var $ZodEmail = /* @__PURE__ */ $constructor("$ZodEmail", (inst, def) => {
	def.pattern ?? (def.pattern = email);
	$ZodStringFormat.init(inst, def);
});
function canParseURL(input) {
	try {
		if (typeof URL !== "undefined" && typeof URL.canParse === "function") return URL.canParse(input);
		new URL(input);
		return true;
	} catch {
		return false;
	}
}
function validateURL(trimmed, def) {
	if (!("normalize" in def) && !("hostname" in def) && !("protocol" in def)) return canParseURL(trimmed) || 2;
	return parseURLObject(trimmed, def);
}
/** Parses a URL while preserving the non-normalizing HTTP guard. */
function parseURLObject(trimmed, def) {
	if (!def.normalize && def.protocol?.source === httpProtocol.source && !/^https?:\/\//i.test(trimmed)) return 1;
	try {
		if (typeof URL !== "undefined") {
			const URLStatic = URL;
			if (typeof URLStatic.parse === "function") return URLStatic.parse(trimmed) ?? 2;
		}
		return new URL(trimmed);
	} catch {
		return 2;
	}
}
var asciiTabOrNewline = /[\t\n\r]/g;
/** The URL parser deletes every ASCII tab, LF and CR from its input before it parses, so `new URL("https://exa\nmple.com")` reports on `example.com`. Applying the same deletion to the returned value closes the half of that divergence which can move the host; the parser's other rewrite, stripping C0 controls at the edges, cannot. */
function stripTabAndNewline(value) {
	return value.replace(asciiTabOrNewline, "");
}
function urlHostnameOk(url, hostname) {
	hostname.lastIndex = 0;
	return hostname.test(url.hostname);
}
function urlProtocolOk(url, protocol) {
	protocol.lastIndex = 0;
	return protocol.test(url.protocol.endsWith(":") ? url.protocol.slice(0, -1) : url.protocol);
}
var $ZodURL = /* @__PURE__ */ $constructor("$ZodURL", (inst, def) => {
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		try {
			const trimmed = payload.value.trim();
			const url = validateURL(trimmed, def);
			if (url === 1) {
				payload.issues.push({
					code: "invalid_format",
					format: "url",
					note: "Invalid URL format",
					input: payload.value,
					inst,
					continue: !def.abort
				});
				return;
			}
			if (url === 2) {
				payload.issues.push({
					code: "invalid_format",
					format: "url",
					input: payload.value,
					inst,
					continue: !def.abort
				});
				return;
			}
			if (url === true) {
				payload.value = stripTabAndNewline(trimmed);
				return;
			}
			if (def.hostname && !urlHostnameOk(url, def.hostname)) payload.issues.push({
				code: "invalid_format",
				format: "url",
				note: "Invalid hostname",
				pattern: def.hostname.source,
				input: payload.value,
				inst,
				continue: !def.abort
			});
			if (def.protocol && !urlProtocolOk(url, def.protocol)) payload.issues.push({
				code: "invalid_format",
				format: "url",
				note: "Invalid protocol",
				pattern: def.protocol.source,
				input: payload.value,
				inst,
				continue: !def.abort
			});
			payload.value = def.normalize ? url.href : stripTabAndNewline(trimmed);
			return;
		} catch (_) {
			payload.issues.push({
				code: "invalid_format",
				format: "url",
				input: payload.value,
				inst,
				continue: !def.abort
			});
		}
	};
});
var $ZodEmoji = /* @__PURE__ */ $constructor("$ZodEmoji", (inst, def) => {
	def.pattern ?? (def.pattern = emoji());
	$ZodStringFormat.init(inst, def);
});
var $ZodNanoID = /* @__PURE__ */ $constructor("$ZodNanoID", (inst, def) => {
	if (def.length !== void 0 && (!Number.isInteger(def.length) || def.length < 1)) throw new Error(`Invalid nanoid length: ${def.length}`);
	def.pattern ?? (def.pattern = def.length === void 0 ? nanoid : nanoidOfLength(def.length));
	$ZodStringFormat.init(inst, def);
});
/**
* @deprecated CUID v1 is deprecated by its authors due to information leakage
* (timestamps embedded in the id). Use {@link $ZodCUID2} instead.
* See https://github.com/paralleldrive/cuid.
*/
var $ZodCUID = /* @__PURE__ */ $constructor("$ZodCUID", (inst, def) => {
	def.pattern ?? (def.pattern = cuid);
	$ZodStringFormat.init(inst, def);
});
var $ZodCUID2 = /* @__PURE__ */ $constructor("$ZodCUID2", (inst, def) => {
	def.pattern ?? (def.pattern = cuid2);
	$ZodStringFormat.init(inst, def);
});
var $ZodULID = /* @__PURE__ */ $constructor("$ZodULID", (inst, def) => {
	def.pattern ?? (def.pattern = ulid);
	$ZodStringFormat.init(inst, def);
});
var $ZodXID = /* @__PURE__ */ $constructor("$ZodXID", (inst, def) => {
	def.pattern ?? (def.pattern = xid);
	$ZodStringFormat.init(inst, def);
});
var $ZodKSUID = /* @__PURE__ */ $constructor("$ZodKSUID", (inst, def) => {
	def.pattern ?? (def.pattern = ksuid);
	$ZodStringFormat.init(inst, def);
});
var $ZodISODateTime = /* @__PURE__ */ $constructor("$ZodISODateTime", (inst, def) => {
	def.pattern ?? (def.pattern = datetime(def));
	$ZodStringFormat.init(inst, def);
});
var $ZodISODate = /* @__PURE__ */ $constructor("$ZodISODate", (inst, def) => {
	def.pattern ?? (def.pattern = date);
	$ZodStringFormat.init(inst, def);
});
var $ZodISOTime = /* @__PURE__ */ $constructor("$ZodISOTime", (inst, def) => {
	def.pattern ?? (def.pattern = time(def));
	$ZodStringFormat.init(inst, def);
});
var $ZodISODuration = /* @__PURE__ */ $constructor("$ZodISODuration", (inst, def) => {
	def.pattern ?? (def.pattern = duration);
	$ZodStringFormat.init(inst, def);
});
var $ZodIPv4 = /* @__PURE__ */ $constructor("$ZodIPv4", (inst, def) => {
	def.pattern ?? (def.pattern = ipv4);
	$ZodStringFormat.init(inst, def);
});
/** An IPv6 address is written with hex digits, colons and dots, and nothing else. The guard is what makes the check below an IPv6 check: `new URL("http://[...]")` parses an authority, not an address, so `@` and `\` re-delimit it and `"::@1\\"` validates against the host `0.0.0.1`. The URL parser also deletes ASCII tab, LF and CR rather than failing, which is how `"::1\n"` validated as `::1`. */
var ipv6Alphabet = /^[0-9a-fA-F:.]+$/;
function isValidIPv6(value) {
	if (!ipv6Alphabet.test(value)) return false;
	return canParseURL(`http://[${value}]`);
}
var $ZodIPv6 = /* @__PURE__ */ $constructor("$ZodIPv6", (inst, def) => {
	def.pattern ?? (def.pattern = ipv6);
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		if (!isValidIPv6(payload.value)) payload.issues.push({
			code: "invalid_format",
			format: "ipv6",
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodCIDRv4 = /* @__PURE__ */ $constructor("$ZodCIDRv4", (inst, def) => {
	def.pattern ?? (def.pattern = cidrv4);
	$ZodStringFormat.init(inst, def);
});
function isValidCIDRv6(value) {
	const parts = value.split("/");
	if (parts.length !== 2) return false;
	const [address, prefix] = parts;
	if (!prefix) return false;
	const prefixNum = Number(prefix);
	if (`${prefixNum}` !== prefix) return false;
	if (prefixNum < 0 || prefixNum > 128) return false;
	return isValidIPv6(address);
}
var $ZodCIDRv6 = /* @__PURE__ */ $constructor("$ZodCIDRv6", (inst, def) => {
	def.pattern ?? (def.pattern = cidrv6);
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		if (!isValidCIDRv6(payload.value)) payload.issues.push({
			code: "invalid_format",
			format: "cidrv6",
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
function isValidBase64(data) {
	if (data === "") return true;
	if (/\s/.test(data)) return false;
	if (data.length % 4 !== 0) return false;
	try {
		atob(data);
		return true;
	} catch {
		return false;
	}
}
var base64Charset = /^[0-9a-zA-Z+/]*={0,2}$/;
var $ZodBase64 = /* @__PURE__ */ $constructor("$ZodBase64", (inst, def) => {
	def.pattern ?? (def.pattern = base64Charset);
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		if (isValidBase64(payload.value)) return;
		payload.issues.push({
			code: "invalid_format",
			format: "base64",
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var base64urlCharset = /^[A-Za-z0-9_-]*$/;
function isValidBase64URL(data) {
	if (!base64urlCharset.test(data)) return false;
	const base64 = data.replace(/[-_]/g, (c) => c === "-" ? "+" : "/");
	return isValidBase64(base64.padEnd(Math.ceil(base64.length / 4) * 4, "="));
}
var $ZodBase64URL = /* @__PURE__ */ $constructor("$ZodBase64URL", (inst, def) => {
	def.pattern ?? (def.pattern = base64urlCharset);
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		if (isValidBase64URL(payload.value)) return;
		payload.issues.push({
			code: "invalid_format",
			format: "base64url",
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodE164 = /* @__PURE__ */ $constructor("$ZodE164", (inst, def) => {
	def.pattern ?? (def.pattern = e164);
	$ZodStringFormat.init(inst, def);
});
function isValidJWT(token, algorithm = null) {
	try {
		const tokensParts = token.split(".");
		if (tokensParts.length !== 3) return false;
		const [header] = tokensParts;
		if (!header) return false;
		const parsedHeader = JSON.parse(atob(header));
		if ("typ" in parsedHeader && parsedHeader?.typ !== "JWT") return false;
		if (!parsedHeader.alg) return false;
		if (algorithm && (!("alg" in parsedHeader) || parsedHeader.alg !== algorithm)) return false;
		return true;
	} catch {
		return false;
	}
}
var $ZodJWT = /* @__PURE__ */ $constructor("$ZodJWT", (inst, def) => {
	$ZodStringFormat.init(inst, def);
	inst._zod.check = (payload) => {
		if (isValidJWT(payload.value, def.alg)) return;
		payload.issues.push({
			code: "invalid_format",
			format: "jwt",
			input: payload.value,
			inst,
			continue: !def.abort
		});
	};
});
var $ZodNumber = /* @__PURE__ */ $constructor("$ZodNumber", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.pattern = number$1;
	inst._zod.parse = (payload, _ctx) => {
		if (def.coerce) try {
			payload.value = Number(payload.value);
		} catch (_) {}
		const input = payload.value;
		if (typeof input === "number" && !Number.isNaN(input) && Number.isFinite(input)) return payload;
		const received = typeof input === "number" ? Number.isNaN(input) ? "NaN" : !Number.isFinite(input) ? String(input) : void 0 : void 0;
		payload.issues.push({
			expected: "number",
			code: "invalid_type",
			input,
			inst,
			...received ? { received } : {}
		});
		return payload;
	};
});
var $ZodNumberFormat = /* @__PURE__ */ $constructor("$ZodNumberFormat", (inst, def) => {
	$ZodCheckNumberFormat.init(inst, def);
	$ZodNumber.init(inst, def);
});
var $ZodBoolean = /* @__PURE__ */ $constructor("$ZodBoolean", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.pattern = boolean$1;
	inst._zod.parse = (payload, _ctx) => {
		if (def.coerce) try {
			payload.value = Boolean(payload.value);
		} catch (_) {}
		const input = payload.value;
		if (typeof input === "boolean") return payload;
		payload.issues.push({
			expected: "boolean",
			code: "invalid_type",
			input,
			inst
		});
		return payload;
	};
});
var $ZodUnknown = /* @__PURE__ */ $constructor("$ZodUnknown", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.parse = (payload) => payload;
});
var $ZodNever = /* @__PURE__ */ $constructor("$ZodNever", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.parse = (payload, _ctx) => {
		payload.issues.push({
			expected: "never",
			code: "invalid_type",
			input: payload.value,
			inst
		});
		return payload;
	};
});
function capSize(inst, size) {
	const caps = sizeCaps(inst._zod.def.checks);
	if (!caps.length) return;
	const cap = Math.min(...caps.map((c) => c[0]));
	const parse = inst._zod.parse;
	inst._zod.parse = (payload, ctx) => {
		const n = size(payload.value);
		if (n > cap && !ctx?.skipChecks && ctx?.direction !== "backward") {
			for (const [max, ch] of sizeCaps(inst._zod.def.checks)) if (n > max && ch._zod.def.when(payload)) {
				const start = payload.issues.length;
				ch._zod.check(payload);
				payload.issues[start].continue = false;
				attachSchema(payload.issues, start, inst);
				return payload;
			}
		}
		return parse(payload, ctx);
	};
}
var arraySize = (input) => Array.isArray(input) ? input.length : -1;
function handleArrayResult(result, final, index) {
	if (result.issues.length) final.issues.push(...prefixIssues(index, result.issues));
	final.value[index] = result.value;
}
var $ZodArray = /* @__PURE__ */ $constructor("$ZodArray", (inst, def) => {
	$ZodType.init(inst, def);
	const memo = globalConfig.memoizer;
	memo?.attach(inst);
	inst._zod.parse = (payload, ctx) => {
		const input = payload.value;
		if (!Array.isArray(input)) {
			payload.issues.push({
				expected: "array",
				code: "invalid_type",
				input,
				inst
			});
			return payload;
		}
		payload.value = memo ? memo.alloc(inst, payload, Array(input.length), ctx) : Array(input.length);
		const proms = [];
		const abortEarly = ctx?.abortEarly;
		for (let i = 0; i < input.length; i++) {
			const item = input[i];
			const result = def.element._zod.run({
				value: item,
				issues: []
			}, ctx);
			if (result instanceof Promise) proms.push(result.then((result) => handleArrayResult(result, payload, i)));
			else {
				handleArrayResult(result, payload, i);
				if (abortEarly && result.issues.length !== 0 && aborted(result)) break;
			}
		}
		if (proms.length) return Promise.all(proms).then(() => payload);
		return payload;
	};
	capSize(inst, arraySize);
});
function handlePropertyResult(result, final, key, input, optin, optout) {
	const isPresent = key in input;
	const isOptionalOut = optout === "optional";
	if (!isPresent && isOptionalOut && optin === "optional") return;
	if (result.issues.length) {
		if (optin !== void 0 && isOptionalOut && !isPresent) return;
		final.issues.push(...prefixIssues(key, result.issues));
	}
	if (!isPresent && optin === void 0) {
		if (!result.issues.length) final.issues.push({
			code: "invalid_type",
			expected: "nonoptional",
			input: void 0,
			path: [key]
		});
		return;
	}
	if (result.value === void 0) {
		if (isPresent || optin === "defaulted" && !isOptionalOut) final.value[key] = void 0;
	} else final.value[key] = result.value;
}
var NO_SYMBOL_KEYS = [];
function normalizeDef(def) {
	const keys = Object.keys(def.shape);
	const ownSymbols = Object.getOwnPropertySymbols(def.shape);
	const symbolKeys = ownSymbols.length ? ownSymbols : NO_SYMBOL_KEYS;
	const allKeys = symbolKeys.length ? [...keys, ...symbolKeys] : keys;
	for (const k of allKeys) if (!def.shape?.[k]?._zod?.traits?.has("$ZodType")) throw new Error(`Invalid element at key "${String(k)}": expected a Zod schema`);
	const okeys = optionalKeys(def.shape);
	return {
		...def,
		allKeys,
		symbolKeys,
		keySet: new Set(keys),
		numKeys: keys.length,
		optionalKeys: new Set(okeys)
	};
}
function handleCatchall(proms, input, payload, ctx, def, inst, abortEarly) {
	const unrecognized = [];
	const keySet = def.keySet;
	const _catchall = def.catchall._zod;
	const t = _catchall.def.type;
	const optin = _catchall.optin;
	const optout = _catchall.optout;
	let seen = 0;
	for (const key in input) {
		if (abortEarly && payload.issues.length !== seen) {
			if (aborted(payload, seen)) break;
			seen = payload.issues.length;
		}
		if (keySet.has(key)) continue;
		if (key === "__proto__") {
			if (t === "never") unrecognized.push(key);
			continue;
		}
		if (t === "never") {
			unrecognized.push(key);
			continue;
		}
		const r = _catchall.run({
			value: input[key],
			issues: []
		}, ctx);
		if (r instanceof Promise) proms.push(r.then((r) => handlePropertyResult(r, payload, key, input, optin, optout)));
		else handlePropertyResult(r, payload, key, input, optin, optout);
	}
	if (unrecognized.length) payload.issues.push({
		code: "unrecognized_keys",
		keys: unrecognized,
		input,
		inst,
		continue: true
	});
	if (!proms.length) return payload;
	return Promise.all(proms).then(() => {
		return payload;
	});
}
var $ZodObject = /* @__PURE__ */ $constructor("$ZodObject", (inst, def) => {
	$ZodType.init(inst, def);
	const desc = Object.getOwnPropertyDescriptor(def, "shape");
	const sh = desc?.get ? desc.get.raw : def.shape ?? {};
	if (sh) {
		const get = () => {
			const newSh = { ...sh };
			Object.defineProperty(def, "shape", { value: newSh });
			get.raw = newSh;
			return newSh;
		};
		get.raw = sh;
		Object.defineProperty(def, "shape", { get });
	}
	const _normalized = cached(() => normalizeDef(def));
	defineLazyInternal(inst, "propValues", (zod) => {
		const shape = zod.def.shape;
		const propValues = {};
		for (const key in shape) {
			const field = shape[key]._zod;
			if (field.values) {
				if (!Object.prototype.hasOwnProperty.call(propValues, key)) assignProp(propValues, key, /* @__PURE__ */ new Set());
				for (const v of field.values) propValues[key].add(v);
				if (field.optin !== void 0) propValues[key].add(void 0);
			}
		}
		return propValues;
	});
	const isObject$1 = isObject;
	const catchall = def.catchall;
	let value;
	const memo = globalConfig.memoizer;
	memo?.attach(inst);
	inst._zod.parse = (payload, ctx) => {
		value ?? (value = _normalized.value);
		const input = payload.value;
		if (!isObject$1(input)) {
			payload.issues.push({
				expected: "object",
				code: "invalid_type",
				input,
				inst
			});
			return payload;
		}
		payload.value = memo ? memo.alloc(inst, payload, {}, ctx) : {};
		const proms = [];
		const shape = value.shape;
		const abortEarly = ctx?.abortEarly;
		let seen = payload.issues.length;
		for (const key of value.allKeys) {
			if (abortEarly && payload.issues.length !== seen) {
				if (aborted(payload, seen)) break;
				seen = payload.issues.length;
			}
			if (key === "__proto__") continue;
			const el = shape[key];
			const optin = el._zod.optin;
			const optout = el._zod.optout;
			const r = el._zod.run({
				value: input[key],
				issues: []
			}, ctx);
			if (r instanceof Promise) proms.push(r.then((r) => handlePropertyResult(r, payload, key, input, optin, optout)));
			else handlePropertyResult(r, payload, key, input, optin, optout);
		}
		if (!catchall) return proms.length ? Promise.all(proms).then(() => payload) : payload;
		return handleCatchall(proms, input, payload, ctx, _normalized.value, inst, abortEarly === true);
	};
});
var $ZodObjectJIT = /* @__PURE__ */ $constructor("$ZodObjectJIT", (inst, def) => {
	$ZodObject.init(inst, def);
	const superParse = inst._zod.parse;
	const _normalized = cached(() => normalizeDef(def));
	const memo = globalConfig.memoizer;
	const generateFastpass = (shape) => {
		const normalized = _normalized.value;
		const syms = normalized.symbolKeys;
		const doc = new Doc(["payload", "ctx"], {
			shape,
			inst,
			memo,
			syms
		});
		const parseStr = (k) => `shape[${k}]._zod.run({ value: input[${k}], issues: [] }, ctx)`;
		const prefixStr = (id, k) => `
          let ${id}_ab = false;
          for (let i = 0; i < ${id}.issues.length; i++) {
            const iss = ${id}.issues[i];
            iss.path = iss.path ? [${k}, ...iss.path] : [${k}];
            payload.issues.push(iss);
            if (iss.continue !== true) ${id}_ab = true;
          }
          if (${id}_ab && ctx && ctx.abortEarly) {
            payload.value = newResult;
            return payload;
          }`;
		doc.write(`const input = payload.value;`);
		const ids = Object.create(null);
		let counter = 0;
		for (const key of normalized.allKeys) ids[key] = `key_${counter++}`;
		doc.write(memo ? `const newResult = memo.alloc(inst, payload, {}, ctx);` : `const newResult = {};`);
		for (const key of normalized.allKeys) {
			if (key === "__proto__") continue;
			const id = ids[key];
			const k = typeof key === "symbol" ? `syms[${syms.indexOf(key)}]` : esc(key);
			const isPresent = `${k} in input`;
			const schema = shape[key];
			const optin = schema?._zod?.optin;
			const isOptionalIn = optin !== void 0;
			const isOptionalOut = schema?._zod?.optout === "optional";
			doc.write(`const ${id} = ${parseStr(k)};`);
			if (isOptionalIn && isOptionalOut) {
				const assign = optin === "optional" ? `${id}_present` : `${id}.value !== undefined || ${id}_present`;
				doc.write(`
        const ${id}_present = ${isPresent};
        if (!${id}.issues.length || ${id}_present) {
          if (${id}.issues.length) {${prefixStr(id, k)}
          }

          if (${assign}) {
            newResult[${k}] = ${id}.value;
          }
        }

      `);
			} else if (!isOptionalIn) doc.write(`
        const ${id}_present = ${isPresent};
        if (${id}.issues.length) {${prefixStr(id, k)}
        }
        if (!${id}_present && !${id}.issues.length) {
          payload.issues.push({
            code: "invalid_type",
            expected: "nonoptional",
            input: undefined,
            path: [${k}]
          });
          if (ctx && ctx.abortEarly) {
            payload.value = newResult;
            return payload;
          }
        }

        if (${id}_present) {
          newResult[${k}] = ${id}.value;
        }

      `);
			else {
				doc.write(`
        if (${id}.issues.length) {${prefixStr(id, k)}
        }
      `);
				if (optin === "defaulted") doc.write(`newResult[${k}] = ${id}.value;`);
				else doc.write(`
        if (${id}.value !== undefined || ${isPresent}) {
          newResult[${k}] = ${id}.value;
        }
      `);
			}
		}
		doc.write(`payload.value = newResult;`);
		doc.write(`return payload;`);
		return doc.compile();
	};
	let fastpass;
	const isObject$2 = isObject;
	const jit = !globalConfig.jitless;
	const fastEnabled = jit && allowsEval.value;
	const catchall = def.catchall;
	let value;
	inst._zod.parse = (payload, ctx) => {
		value ?? (value = _normalized.value);
		const input = payload.value;
		if (!isObject$2(input)) {
			payload.issues.push({
				expected: "object",
				code: "invalid_type",
				input,
				inst
			});
			return payload;
		}
		if (jit && fastEnabled && ctx?.async === false && ctx.jitless !== true) {
			if (!fastpass) fastpass = generateFastpass(def.shape);
			payload = fastpass(payload, ctx);
			if (!catchall) return payload;
			return handleCatchall([], input, payload, ctx, value, inst, ctx?.abortEarly === true);
		}
		return superParse(payload, ctx);
	};
});
function handleUnionResults(results, final, inst, ctx) {
	for (const result of results) if (result.issues.length === 0) {
		final.value = result.value;
		return final;
	}
	const nonaborted = results.filter((r) => !aborted(r));
	if (nonaborted.length === 1) {
		final.value = nonaborted[0].value;
		return nonaborted[0];
	}
	final.issues.push({
		code: "invalid_union",
		input: final.value,
		inst,
		errors: results.map((result) => result.issues.map((iss) => finalizeIssue(iss, ctx, config())))
	});
	return final;
}
var $ZodUnion = /* @__PURE__ */ $constructor("$ZodUnion", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "optin", (zod) => zod.def.options.some((o) => o._zod.optin === "defaulted") ? "defaulted" : zod.def.options.some((o) => o._zod.optin !== void 0) ? "optional" : void 0);
	defineLazyInternal(inst, "optout", (zod) => zod.def.options.some((o) => o._zod.optout === "optional") ? "optional" : void 0);
	defineLazyInternal(inst, "values", (zod) => {
		if (zod.def.options.every((o) => o._zod.values)) return new Set(zod.def.options.flatMap((option) => Array.from(option._zod.values)));
	});
	defineLazyInternal(inst, "pattern", (zod) => {
		if (zod.def.options.every((o) => o._zod.pattern)) {
			const patterns = zod.def.options.map((o) => o._zod.pattern);
			return new RegExp(`^(${patterns.map((p) => cleanRegex(p.source)).join("|")})$`);
		}
	});
	const first = def.options.length === 1 ? def.options[0]._zod.run : null;
	inst._zod.parse = (payload, ctx) => {
		if (first) return first(payload, ctx);
		let async = false;
		const results = [];
		for (const option of def.options) {
			const result = option._zod.run({
				value: payload.value,
				issues: []
			}, ctx);
			if (result instanceof Promise) {
				results.push(result);
				async = true;
			} else {
				if (result.issues.length === 0) return result;
				results.push(result);
			}
		}
		if (!async) return handleUnionResults(results, payload, inst, ctx);
		return Promise.all(results).then((results) => {
			return handleUnionResults(results, payload, inst, ctx);
		});
	};
});
var $ZodIntersection = /* @__PURE__ */ $constructor("$ZodIntersection", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.parse = (payload, ctx) => {
		const input = payload.value;
		const left = def.left._zod.run({
			value: input,
			issues: []
		}, ctx);
		const right = def.right._zod.run({
			value: input,
			issues: []
		}, ctx);
		if (left instanceof Promise || right instanceof Promise) return Promise.all([left, right]).then(([left, right]) => {
			return handleIntersectionResults(payload, left, right);
		});
		return handleIntersectionResults(payload, left, right);
	};
});
function mergeValues(a, b) {
	if (a === b) return {
		valid: true,
		data: a
	};
	if (a instanceof Date && b instanceof Date && +a === +b) return {
		valid: true,
		data: a
	};
	if (isPlainObject(a) && isPlainObject(b)) {
		const bKeys = Object.keys(b);
		const sharedKeys = Object.keys(a).filter((key) => bKeys.indexOf(key) !== -1);
		const newObj = {
			...a,
			...b
		};
		if (Object.prototype.hasOwnProperty.call(newObj, "__proto__")) delete newObj.__proto__;
		for (const key of sharedKeys) {
			if (key === "__proto__") continue;
			const sharedValue = mergeValues(a[key], b[key]);
			if (!sharedValue.valid) return {
				valid: false,
				mergeErrorPath: [key, ...sharedValue.mergeErrorPath]
			};
			newObj[key] = sharedValue.data;
		}
		return {
			valid: true,
			data: newObj
		};
	}
	if (Array.isArray(a) && Array.isArray(b)) {
		if (a.length !== b.length) return {
			valid: false,
			mergeErrorPath: []
		};
		const newArray = [];
		for (let index = 0; index < a.length; index++) {
			const itemA = a[index];
			const itemB = b[index];
			const sharedValue = mergeValues(itemA, itemB);
			if (!sharedValue.valid) return {
				valid: false,
				mergeErrorPath: [index, ...sharedValue.mergeErrorPath]
			};
			newArray.push(sharedValue.data);
		}
		return {
			valid: true,
			data: newArray
		};
	}
	return {
		valid: false,
		mergeErrorPath: []
	};
}
function handleIntersectionResults(result, left, right) {
	const unrecKeys = /* @__PURE__ */ new Map();
	let unrecIssue;
	const keyIssues = /* @__PURE__ */ new Map();
	const collect = (iss, side) => {
		let keys;
		if (iss.code === "unrecognized_keys" && !iss.path?.length) {
			unrecIssue ?? (unrecIssue = iss);
			keys = iss.keys;
		} else if (iss.code === "invalid_key" && iss.origin === "record" && iss.path?.length === 1) {
			const k = String(iss.path[0]);
			if (!keyIssues.has(k)) keyIssues.set(k, iss);
			keys = [k];
		} else return false;
		for (const k of keys) {
			if (!unrecKeys.has(k)) unrecKeys.set(k, {});
			unrecKeys.get(k)[side] = true;
		}
		return true;
	};
	for (const iss of left.issues) if (!collect(iss, "l")) result.issues.push(iss);
	for (const iss of right.issues) if (!collect(iss, "r")) result.issues.push(iss);
	const bothKeys = [...unrecKeys].filter(([, f]) => f.l && f.r).map(([k]) => k);
	if (bothKeys.length) {
		const aggregated = unrecIssue ? bothKeys.filter((k) => unrecIssue.keys.includes(k)) : [];
		if (aggregated.length) result.issues.push({
			...unrecIssue,
			keys: aggregated
		});
		for (const k of bothKeys) if (!aggregated.includes(k) && keyIssues.has(k)) result.issues.push(keyIssues.get(k));
	}
	const merged = mergeValues(left.value, right.value);
	if (!merged.valid) {
		if (aborted(result)) return result;
		throw new Error(`Unmergable intersection. Error path: ${JSON.stringify(merged.mergeErrorPath)}`);
	}
	result.value = merged.data;
	return result;
}
var $ZodTuple = /* @__PURE__ */ $constructor("$ZodTuple", (inst, def) => {
	$ZodType.init(inst, def);
	const items = def.items;
	const memo = globalConfig.memoizer;
	memo?.attach(inst);
	inst._zod.parse = (payload, ctx) => {
		const input = payload.value;
		if (!Array.isArray(input)) {
			payload.issues.push({
				input,
				inst,
				expected: "tuple",
				code: "invalid_type"
			});
			return payload;
		}
		payload.value = memo ? memo.alloc(inst, payload, [], ctx) : [];
		const proms = [];
		const optinStart = getTupleOptStart(items, "optin");
		const optoutStart = getTupleOptStart(items, "optout");
		if (!def.rest) {
			if (input.length < optinStart) {
				payload.issues.push({
					code: "too_small",
					minimum: optinStart,
					inclusive: true,
					input,
					inst,
					origin: "array"
				});
				return payload;
			}
			if (input.length > items.length) payload.issues.push({
				code: "too_big",
				maximum: items.length,
				inclusive: true,
				input,
				inst,
				origin: "array"
			});
		}
		const itemResults = new Array(items.length);
		const abortEarly = def.rest ? ctx?.abortEarly : void 0;
		let itemAborted = false;
		for (let i = 0; i < items.length; i++) {
			const r = items[i]._zod.run({
				value: input[i],
				issues: []
			}, ctx);
			if (r instanceof Promise) proms.push(r.then((rr) => {
				itemResults[i] = rr;
			}));
			else {
				itemResults[i] = r;
				if (abortEarly && !itemAborted && r.issues.length) itemAborted = aborted(r);
			}
		}
		if (def.rest && !itemAborted) {
			let i = items.length - 1;
			const rest = input.slice(items.length);
			let seen = payload.issues.length;
			for (const el of rest) {
				if (abortEarly && payload.issues.length !== seen) {
					if (aborted(payload, seen)) break;
					seen = payload.issues.length;
				}
				i++;
				const result = def.rest._zod.run({
					value: el,
					issues: []
				}, ctx);
				if (result instanceof Promise) proms.push(result.then((r) => handleTupleResult(r, payload, i)));
				else handleTupleResult(result, payload, i);
			}
		}
		if (proms.length) return Promise.all(proms).then(() => handleTupleResults(itemResults, payload, items, input, optoutStart));
		return handleTupleResults(itemResults, payload, items, input, optoutStart);
	};
});
function getTupleOptStart(items, key) {
	for (let i = items.length - 1; i >= 0; i--) if (!(key === "optin" ? items[i]._zod.optin !== void 0 : items[i]._zod.optout === "optional")) return i + 1;
	return 0;
}
function handleTupleResult(result, final, index) {
	if (result.issues.length) final.issues.push(...prefixIssues(index, result.issues));
	final.value[index] = result.value;
}
function handleTupleResults(itemResults, final, items, input, optoutStart) {
	for (let i = 0; i < items.length; i++) {
		const r = itemResults[i];
		const isPresent = i < input.length;
		if (!isPresent && i >= optoutStart && items[i]._zod.optin === "optional") {
			final.value.length = i;
			break;
		}
		if (r.issues.length) {
			if (!isPresent && i >= optoutStart) {
				final.value.length = i;
				break;
			}
			final.issues.push(...prefixIssues(i, r.issues));
		}
		final.value[i] = r.value;
	}
	for (let i = final.value.length - 1; i >= input.length; i--) if (items[i]._zod.optout === "optional" && final.value[i] === void 0) final.value.length = i;
	else break;
	return final;
}
var $ZodRecord = /* @__PURE__ */ $constructor("$ZodRecord", (inst, def) => {
	$ZodType.init(inst, def);
	const memo = globalConfig.memoizer;
	memo?.attach(inst);
	inst._zod.parse = (payload, ctx) => {
		const input = payload.value;
		if (!isPlainObject(input)) {
			payload.issues.push({
				expected: "record",
				code: "invalid_type",
				input,
				inst
			});
			return payload;
		}
		const proms = [];
		const values = def.keyType._zod.values;
		if (values && !def.partial) {
			payload.value = memo ? memo.alloc(inst, payload, {}, ctx) : {};
			const recordKeys = /* @__PURE__ */ new Set();
			for (const key of values) if (typeof key === "string" || typeof key === "number" || typeof key === "symbol") {
				recordKeys.add(typeof key === "number" ? key.toString() : key);
				if (key === "__proto__") continue;
				const keyResult = def.keyType._zod.run({
					value: key,
					issues: []
				}, ctx);
				if (keyResult instanceof Promise) throw new Error("Async schemas not supported in object keys currently");
				if (keyResult.issues.length) {
					payload.issues.push({
						code: "invalid_key",
						origin: "record",
						issues: keyResult.issues.map((iss) => finalizeIssue(iss, ctx, config())),
						input: key,
						path: [key],
						inst
					});
					continue;
				}
				const outKey = keyResult.value;
				if (outKey === "__proto__") continue;
				const result = def.valueType._zod.run({
					value: input[key],
					issues: []
				}, ctx);
				if (result instanceof Promise) proms.push(result.then((result) => {
					if (result.issues.length) payload.issues.push(...prefixIssues(key, result.issues));
					payload.value[outKey] = result.value;
				}));
				else {
					if (result.issues.length) payload.issues.push(...prefixIssues(key, result.issues));
					payload.value[outKey] = result.value;
				}
			}
			let unrecognized;
			for (const key in input) if (!recordKeys.has(key)) if (def.mode === "loose") {
				if (key === "__proto__") continue;
				payload.value[key] = input[key];
			} else {
				unrecognized = unrecognized ?? [];
				unrecognized.push(key);
			}
			if (unrecognized && unrecognized.length > 0) payload.issues.push({
				code: "unrecognized_keys",
				input,
				inst,
				keys: unrecognized,
				continue: true
			});
		} else {
			payload.value = memo ? memo.alloc(inst, payload, {}, ctx) : {};
			let unrecognized;
			for (const key of Reflect.ownKeys(input)) {
				if (key === "__proto__") continue;
				if (!Object.prototype.propertyIsEnumerable.call(input, key)) continue;
				let keyResult = def.keyType._zod.run({
					value: key,
					issues: []
				}, ctx);
				if (keyResult instanceof Promise) throw new Error("Async schemas not supported in object keys currently");
				if (typeof key === "string" && number$1.test(key) && keyResult.issues.length) {
					const retryResult = def.keyType._zod.run({
						value: Number(key),
						issues: []
					}, ctx);
					if (retryResult instanceof Promise) throw new Error("Async schemas not supported in object keys currently");
					if (retryResult.issues.length === 0) keyResult = retryResult;
				}
				if (keyResult.issues.length) {
					if (def.mode === "loose") payload.value[key] = input[key];
					else if (values) {
						unrecognized = unrecognized ?? [];
						unrecognized.push(key);
					} else payload.issues.push({
						code: "invalid_key",
						origin: "record",
						issues: keyResult.issues.map((iss) => finalizeIssue(iss, ctx, config())),
						input: key,
						path: [key],
						inst
					});
					continue;
				}
				const outKey = keyResult.value;
				if (outKey === "__proto__") continue;
				const result = def.valueType._zod.run({
					value: input[key],
					issues: []
				}, ctx);
				if (result instanceof Promise) proms.push(result.then((result) => {
					if (result.issues.length) payload.issues.push(...prefixIssues(key, result.issues));
					payload.value[outKey] = result.value;
				}));
				else {
					if (result.issues.length) payload.issues.push(...prefixIssues(key, result.issues));
					payload.value[outKey] = result.value;
				}
			}
			if (unrecognized && unrecognized.length > 0) payload.issues.push({
				code: "unrecognized_keys",
				input,
				inst,
				keys: unrecognized,
				continue: true
			});
		}
		if (proms.length) return Promise.all(proms).then(() => payload);
		return payload;
	};
});
var $ZodEnum = /* @__PURE__ */ $constructor("$ZodEnum", (inst, def) => {
	$ZodType.init(inst, def);
	const values = getEnumValues(def.entries);
	const valuesSet = new Set(values);
	inst._zod.values = valuesSet;
	defineLazyInternal(inst, "pattern", (zod) => {
		const patternValues = getEnumValues(zod.def.entries).filter((k) => propertyKeyTypes.has(typeof k));
		return new RegExp(patternValues.length ? `^(${patternValues.map((o) => escapeRegex(o.toString())).join("|")})$` : "^[^\\s\\S]$");
	});
	inst._zod.parse = (payload, _ctx) => {
		const input = payload.value;
		if (valuesSet.has(input)) return payload;
		payload.issues.push({
			code: "invalid_value",
			values,
			input,
			inst
		});
		return payload;
	};
});
var $ZodLiteral = /* @__PURE__ */ $constructor("$ZodLiteral", (inst, def) => {
	$ZodType.init(inst, def);
	const values = new Set(def.values);
	inst._zod.values = values;
	defineLazyInternal(inst, "pattern", (zod) => {
		const vals = zod.def.values;
		return new RegExp(vals.length ? `^(${vals.map((o) => typeof o === "string" ? escapeRegex(o) : o ? escapeRegex(o.toString()) : String(o)).join("|")})$` : "^[^\\s\\S]$");
	});
	inst._zod.parse = (payload, _ctx) => {
		const input = payload.value;
		if (values.has(input)) return payload;
		payload.issues.push({
			code: "invalid_value",
			values: def.values,
			input,
			inst
		});
		return payload;
	};
});
var $ZodTransform = /* @__PURE__ */ $constructor("$ZodTransform", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.optin = "optional";
	globalConfig.memoizer?.guard(inst);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") throw new $ZodEncodeError(inst.constructor.name);
		const _out = def.transform(payload.value, payload);
		if (ctx.async) return (_out instanceof Promise ? _out : Promise.resolve(_out)).then((output) => {
			payload.value = output;
			return payload;
		});
		if (_out instanceof Promise) throw new $ZodAsyncError();
		payload.value = _out;
		return payload;
	};
});
function handleOptionalResult(payload, result) {
	payload.value = result.issues.length ? void 0 : result.value;
	return payload;
}
var $ZodOptional = /* @__PURE__ */ $constructor("$ZodOptional", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "optin", (zod) => zod.def.innerType._zod.optin === "defaulted" ? "defaulted" : "optional");
	inst._zod.optout = "optional";
	defineLazyInternal(inst, "values", (zod) => {
		const values = zod.def.innerType._zod.values;
		return values ? new Set([...values, void 0]) : void 0;
	});
	defineLazyInternal(inst, "pattern", (zod) => {
		const pattern = zod.def.innerType._zod.pattern;
		return pattern ? new RegExp(`^(${cleanRegex(pattern.source)})?$`) : void 0;
	});
	inst._zod.parse = (payload, ctx) => {
		if (payload.value === void 0) {
			if (def.innerType._zod.optin !== "defaulted") return payload;
			const result = def.innerType._zod.run({
				value: payload.value,
				issues: []
			}, ctx);
			if (result instanceof Promise) return result.then((result) => handleOptionalResult(payload, result));
			return handleOptionalResult(payload, result);
		}
		return def.innerType._zod.run(payload, ctx);
	};
});
var $ZodExactOptional = /* @__PURE__ */ $constructor("$ZodExactOptional", (inst, def) => {
	$ZodOptional.init(inst, def);
	defineLazyInternal(inst, "values", (zod) => zod.def.innerType._zod.values);
	defineLazyInternal(inst, "pattern", (zod) => zod.def.innerType._zod.pattern);
	inst._zod.parse = (payload, ctx) => {
		return def.innerType._zod.run(payload, ctx);
	};
});
var $ZodNullable = /* @__PURE__ */ $constructor("$ZodNullable", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "optin", (zod) => zod.def.innerType._zod.optin);
	defineLazyInternal(inst, "optout", (zod) => zod.def.innerType._zod.optout);
	defineLazyInternal(inst, "pattern", (zod) => {
		const pattern = zod.def.innerType._zod.pattern;
		return pattern ? new RegExp(`^(${cleanRegex(pattern.source)}|null)$`) : void 0;
	});
	defineLazyInternal(inst, "values", (zod) => {
		return zod.def.innerType._zod.values ? new Set([...zod.def.innerType._zod.values, null]) : void 0;
	});
	inst._zod.parse = (payload, ctx) => {
		if (payload.value === null) return payload;
		return def.innerType._zod.run(payload, ctx);
	};
});
var $ZodDefault = /* @__PURE__ */ $constructor("$ZodDefault", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.optin = "defaulted";
	defineLazyInternal(inst, "values", (zod) => zod.def.innerType._zod.values);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") return def.innerType._zod.run(payload, ctx);
		if (payload.value === void 0) {
			payload.value = def.defaultValue;
			/**
			* $ZodDefault returns the default value immediately in forward direction.
			* It doesn't pass the default value into the validator ("prefault"). There's no reason to pass the default value through validation. The validity of the default is enforced by TypeScript statically. Otherwise, it's the responsibility of the user to ensure the default is valid. In the case of pipes with divergent in/out types, you can specify the default on the `in` schema of your ZodPipe to set a "prefault" for the pipe.   */
			return payload;
		}
		const result = def.innerType._zod.run(payload, ctx);
		if (result instanceof Promise) return result.then((result) => handleDefaultResult(result, def));
		return handleDefaultResult(result, def);
	};
});
function handleDefaultResult(payload, def) {
	if (payload.value === void 0) payload.value = def.defaultValue;
	return payload;
}
var $ZodPrefault = /* @__PURE__ */ $constructor("$ZodPrefault", (inst, def) => {
	$ZodType.init(inst, def);
	inst._zod.optin = "defaulted";
	defineLazyInternal(inst, "values", (zod) => zod.def.innerType._zod.values);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") return def.innerType._zod.run(payload, ctx);
		if (payload.value === void 0) payload.value = def.defaultValue;
		return def.innerType._zod.run(payload, ctx);
	};
});
var $ZodNonOptional = /* @__PURE__ */ $constructor("$ZodNonOptional", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "values", (zod) => {
		const v = zod.def.innerType._zod.values;
		return v ? new Set([...v].filter((x) => x !== void 0)) : void 0;
	});
	inst._zod.parse = (payload, ctx) => {
		const result = def.innerType._zod.run(payload, ctx);
		if (result instanceof Promise) return result.then((result) => handleNonOptionalResult(result, inst));
		return handleNonOptionalResult(result, inst);
	};
});
function handleNonOptionalResult(payload, inst) {
	if (!payload.issues.length && payload.value === void 0) payload.issues.push({
		code: "invalid_type",
		expected: "nonoptional",
		input: payload.value,
		inst
	});
	return payload;
}
function handleCatchResult(payload, result, def, ctx) {
	if (!result.issues.length) {
		payload.value = result.value;
		if (result.memo) payload.memo = true;
		return payload;
	}
	payload.value = def.catchValue({
		...result,
		value: payload.value,
		error: { issues: result.issues.map((iss) => finalizeIssue(iss, ctx, config())) },
		input: payload.value
	});
	return payload;
}
var $ZodCatch = /* @__PURE__ */ $constructor("$ZodCatch", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "optin", (zod) => zod.def.innerType._zod.optin === "defaulted" ? "defaulted" : "optional");
	defineLazyInternal(inst, "optout", (zod) => zod.def.innerType._zod.optout);
	defineLazyInternal(inst, "values", (zod) => zod.def.innerType._zod.values);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") return def.innerType._zod.run(payload, ctx);
		const result = def.innerType._zod.run({
			value: payload.value,
			issues: []
		}, ctx);
		if (result instanceof Promise) return result.then((result) => handleCatchResult(payload, result, def, ctx));
		return handleCatchResult(payload, result, def, ctx);
	};
});
var $ZodPipe = /* @__PURE__ */ $constructor("$ZodPipe", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "values", (zod) => zod.def.in._zod.values);
	defineLazyInternal(inst, "optin", (zod) => zod.def.in._zod.optin);
	defineLazyInternal(inst, "optout", (zod) => zod.def.out._zod.optout);
	defineLazyInternal(inst, "propValues", (zod) => zod.def.in._zod.propValues);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") {
			const right = def.out._zod.run(payload, ctx);
			if (right instanceof Promise) return right.then((right) => handlePipeResult(right, def.in, ctx));
			return handlePipeResult(right, def.in, ctx);
		}
		const left = def.in._zod.run(payload, ctx);
		if (left instanceof Promise) return left.then((left) => handlePipeResult(left, def.out, ctx));
		return handlePipeResult(left, def.out, ctx);
	};
});
function handlePipeResult(left, next, ctx) {
	if (left.issues.some((iss) => iss.code !== "unrecognized_keys")) {
		left.aborted = true;
		return left;
	}
	return next._zod.run({
		value: left.value,
		issues: left.issues
	}, ctx);
}
var $ZodReadonly = /* @__PURE__ */ $constructor("$ZodReadonly", (inst, def) => {
	$ZodType.init(inst, def);
	defineLazyInternal(inst, "propValues", (zod) => zod.def.innerType._zod.propValues);
	defineLazyInternal(inst, "values", (zod) => zod.def.innerType._zod.values);
	defineLazyInternal(inst, "optin", (zod) => zod.def.innerType?._zod?.optin);
	defineLazyInternal(inst, "optout", (zod) => zod.def.innerType?._zod?.optout);
	inst._zod.parse = (payload, ctx) => {
		if (ctx.direction === "backward") return def.innerType._zod.run(payload, ctx);
		const result = def.innerType._zod.run(payload, ctx);
		if (result instanceof Promise) return result.then(handleReadonlyResult);
		return handleReadonlyResult(result);
	};
});
function handleReadonlyResult(payload) {
	if (!payload.memo) payload.value = Object.freeze(payload.value);
	return payload;
}
var $ZodCustom = /* @__PURE__ */ $constructor("$ZodCustom", (inst, def) => {
	$ZodCheck.init(inst, def);
	$ZodType.init(inst, def);
	inst._zod.parse = (payload, _) => {
		return payload;
	};
	inst._zod.check = (payload) => {
		const input = payload.value;
		const r = def.fn(input);
		if (r instanceof Promise) return r.then((r) => handleRefineResult(r, payload, input, inst));
		handleRefineResult(r, payload, input, inst);
	};
});
function handleRefineResult(result, payload, input, inst) {
	if (!result) {
		const _iss = {
			code: "custom",
			input,
			inst,
			path: [...inst._zod.def.path ?? []],
			continue: !inst._zod.def.abort
		};
		if (inst._zod.def.params) _iss.params = inst._zod.def.params;
		payload.issues.push(issue(_iss));
	}
}
//#endregion
//#region node_modules/zod/v4/core/memoizer.js
var $ZodCyclicError = class extends Error {
	constructor() {
		super(`Cannot parse a reference cycle that closes through a transform`);
		this.name = "ZodCyclicError";
	}
};
/** Keyed off the context object every schema in one parse call already shares. */
var STATE = "~memo";
var NO_ISSUES = [];
function isRef(value) {
	return value !== null && typeof value === "object";
}
function cloneIssues(issues) {
	return issues.map((iss) => iss.path ? {
		...iss,
		path: iss.path.slice()
	} : { ...iss });
}
var recursive = /* @__PURE__ */ new WeakMap();
/** What the walk established, in order of certainty: ordered so the strongest answer among children wins. */
var NONE = 0;
var ASSUMED = 1;
var PROVEN = 2;
/** Whether this schema's subtree contains a cycle, so one parse can re-enter it. */
function isRecursive(inst, stack, resolve) {
	const cached = recursive.get(inst);
	if (cached !== void 0) return cached ? PROVEN : NONE;
	if (stack.has(inst)) return PROVEN;
	stack.add(inst);
	let result = NONE;
	const check = (child) => {
		if (result !== PROVEN && child?._zod) {
			const answer = isRecursive(child, stack, resolve);
			if (answer > result) result = answer;
		}
	};
	const shape = (sh, spread) => {
		let answer = NONE;
		for (const key of Reflect.ownKeys(sh)) {
			const desc = Object.getOwnPropertyDescriptor(sh, key);
			if (spread && !desc.enumerable) continue;
			const child = desc.get ? ASSUMED : desc.value?._zod ? isRecursive(desc.value, stack, resolve) : NONE;
			if (child > answer) answer = child;
		}
		return answer;
	};
	const merge = (answer) => {
		if (answer > result) result = answer;
	};
	const def = inst._zod.def;
	switch (def.type) {
		case "object": {
			const raw = rawShape(def);
			merge(raw ? shape(raw, true) : ASSUMED);
			check(def.catchall);
			break;
		}
		case "array":
			check(def.element);
			break;
		case "tuple":
			for (const el of def.items) check(el);
			check(def.rest);
			break;
		case "record":
		case "map":
			check(def.keyType);
			check(def.valueType);
			break;
		case "set":
			check(def.valueType);
			break;
		case "union":
			for (const el of def.options) check(el);
			break;
		case "intersection":
			check(def.left);
			check(def.right);
			break;
		case "optional":
		case "nullable":
		case "default":
		case "prefault":
		case "catch":
		case "readonly":
		case "nonoptional":
		case "promise":
		case "success":
			check(def.innerType);
			break;
		case "pipe":
			check(def.in);
			check(def.out);
			break;
		case "function":
			check(def.input);
			check(def.output);
			break;
		case "lazy": {
			const inner = def._cachedInner ?? (resolve ? inst._zod.innerType : void 0);
			merge(inner ? isRecursive(inner, stack, false) : ASSUMED);
			break;
		}
		case "template_literal":
		case "string":
		case "number":
		case "int":
		case "boolean":
		case "bigint":
		case "symbol":
		case "undefined":
		case "null":
		case "void":
		case "never":
		case "any":
		case "unknown":
		case "date":
		case "nan":
		case "enum":
		case "literal":
		case "file":
		case "transform":
		case "custom": break;
		default: for (const key in def) {
			const desc = Object.getOwnPropertyDescriptor(def, key);
			if (!desc || desc.get) continue;
			const value = desc.value;
			if (!value || typeof value !== "object") continue;
			if (value._zod) check(value);
			else if (Array.isArray(value)) for (const el of value) check(el);
		}
	}
	stack.delete(inst);
	return settle(inst, result);
}
/** An assumed answer must not outlive the resolution that settles it, so only a certain one is cached. */
function settle(inst, answer) {
	if (answer !== ASSUMED) recursive.set(inst, answer === PROVEN);
	return answer;
}
function bucketFor(state, inst) {
	let bucket = state.buckets.get(inst);
	if (!bucket) {
		bucket = /* @__PURE__ */ new WeakMap();
		state.buckets.set(inst, bucket);
	}
	return bucket;
}
var handoff;
var open$1 = [];
var memo = {
	alloc(_inst, payload, empty) {
		const bucket = handoff;
		if (!bucket) return empty;
		handoff = void 0;
		const entry = {
			value: empty,
			issues: null
		};
		bucket.set(payload.value, entry);
		open$1.push(entry);
		return empty;
	},
	guard(inst) {
		var _a;
		(_a = inst._zod).deferred ?? (_a.deferred = []);
		inst._zod.deferred.push(() => {
			const base = inst._zod.parse;
			const wrapped = (payload, ctx) => {
				if (ctx.direction !== "backward" && isBackEdge(ctx, payload.value)) throw new $ZodCyclicError();
				return base(payload, ctx);
			};
			inst._zod.parse = wrapped;
			if (inst._zod.run === base) inst._zod.run = wrapped;
		});
	},
	attach(inst) {
		var _a;
		let isRecursiveInst;
		let rechecked = false;
		let lastCtx;
		let lastBucket;
		(_a = inst._zod).deferred ?? (_a.deferred = []);
		inst._zod.deferred.push(() => {
			const base = inst._zod.parse;
			const wrapped = (payload, ctx) => {
				if (isRecursiveInst === void 0) {
					const walked = isRecursive(inst, /* @__PURE__ */ new Set(), false);
					if (walked === NONE) {
						inst._zod.parse = base;
						if (inst._zod.run === wrapped) inst._zod.run = base;
						return base(payload, ctx);
					}
					if (walked === PROVEN || rechecked) isRecursiveInst = true;
					else rechecked = true;
				}
				const input = payload.value;
				if (!isRef(input)) return base(payload, ctx);
				let state = ctx[STATE];
				if (!state) {
					state = {
						buckets: /* @__PURE__ */ new WeakMap(),
						backEdges: void 0
					};
					ctx[STATE] = state;
				}
				let bucket;
				if (lastCtx === ctx) bucket = lastBucket;
				else {
					bucket = bucketFor(state, inst);
					lastCtx = ctx;
					lastBucket = bucket;
				}
				const hit = bucket.get(input);
				if (hit) {
					payload.value = hit.value;
					if (hit.issues) {
						if (hit.issues.length) payload.issues.push(...cloneIssues(hit.issues));
					} else {
						payload.memo = true;
						state.backEdges ?? (state.backEdges = /* @__PURE__ */ new WeakSet());
						state.backEdges.add(hit.value);
					}
					return payload;
				}
				handoff = bucket;
				const depth = open$1.length;
				const result = base(payload, ctx);
				handoff = void 0;
				const entry = open$1.length > depth ? open$1.pop() : void 0;
				if (result instanceof Promise) return result.then((r) => {
					if (entry) entry.issues = r.issues.length ? cloneIssues(r.issues) : NO_ISSUES;
					return r;
				});
				if (entry) entry.issues = result.issues.length ? cloneIssues(result.issues) : NO_ISSUES;
				return result;
			};
			inst._zod.parse = wrapped;
			if (inst._zod.run === base) inst._zod.run = wrapped;
		});
	}
};
/** The memoizer that gives containers cycle support. `zod` installs it by default; `zod/mini` opts in with `config({ memoizer: memoizer() })`. */
function memoizer() {
	return memo;
}
/** Whether this value is a node a back-edge resolved to before it finished. */
function isBackEdge(ctx, value) {
	const backEdges = ctx[STATE]?.backEdges;
	return backEdges !== void 0 && isRef(value) && backEdges.has(value);
}
//#endregion
//#region node_modules/zod/v4/locales/en.js
var error = () => {
	const Sizable = {
		string: {
			unit: "characters",
			verb: "to have"
		},
		file: {
			unit: "bytes",
			verb: "to have"
		},
		array: {
			unit: "items",
			verb: "to have"
		},
		set: {
			unit: "items",
			verb: "to have"
		},
		map: {
			unit: "entries",
			verb: "to have"
		}
	};
	function getSizing(origin) {
		return Sizable[origin] ?? null;
	}
	const FormatDictionary = {
		regex: "input",
		email: "email address",
		url: "URL",
		emoji: "emoji",
		uuid: "UUID",
		uuidv4: "UUIDv4",
		uuidv6: "UUIDv6",
		nanoid: "nanoid",
		guid: "GUID",
		cuid: "cuid",
		cuid2: "cuid2",
		ulid: "ULID",
		xid: "XID",
		ksuid: "KSUID",
		datetime: "ISO datetime",
		date: "ISO date",
		time: "ISO time",
		duration: "ISO duration",
		ipv4: "IPv4 address",
		ipv6: "IPv6 address",
		mac: "MAC address",
		cidrv4: "IPv4 range",
		cidrv6: "IPv6 range",
		base64: "base64-encoded string",
		base64url: "base64url-encoded string",
		json_string: "JSON string",
		e164: "E.164 number",
		currency_code: "currency code",
		credit_card: "credit card number",
		iban: "IBAN",
		jwt: "JWT",
		template_literal: "input"
	};
	const TypeDictionary = { nan: "NaN" };
	function getTypeName(type, input) {
		if (type === "number" && typeof input === "number" && !Number.isFinite(input)) return String(input);
		return TypeDictionary[type] ?? type;
	}
	return (issue) => {
		switch (issue.code) {
			case "invalid_type": return `Invalid input: expected ${getTypeName(issue.expected)}, received ${getTypeName(parsedType(issue.input), issue.input)}`;
			case "invalid_value":
				if (issue.values.length === 1) return `Invalid input: expected ${stringifyPrimitive(issue.values[0])}`;
				return `Invalid option: expected one of ${joinValues(issue.values, "|")}`;
			case "too_big": {
				const adj = issue.exact ? "exactly " : issue.inclusive ? "<=" : "<";
				const sizing = getSizing(issue.origin);
				if (sizing) return `Too big: expected ${issue.origin ?? "value"} to have ${adj}${issue.maximum.toString()} ${sizing.unit ?? "elements"}`;
				return `Too big: expected ${issue.origin ?? "value"} to be ${adj}${issue.maximum.toString()}`;
			}
			case "too_small": {
				const adj = issue.exact ? "exactly " : issue.inclusive ? ">=" : ">";
				const sizing = getSizing(issue.origin);
				if (sizing) return `Too small: expected ${issue.origin} to have ${adj}${issue.minimum.toString()} ${sizing.unit}`;
				return `Too small: expected ${issue.origin} to be ${adj}${issue.minimum.toString()}`;
			}
			case "invalid_format": {
				const _issue = issue;
				if (_issue.format === "starts_with") return `Invalid string: must start with "${_issue.prefix}"`;
				if (_issue.format === "ends_with") return `Invalid string: must end with "${_issue.suffix}"`;
				if (_issue.format === "includes") return `Invalid string: must include "${_issue.includes}"`;
				if (_issue.format === "regex") return `Invalid string: must match pattern ${_issue.pattern}`;
				return `Invalid ${FormatDictionary[_issue.format] ?? issue.format}`;
			}
			case "not_multiple_of": return `Invalid number: must be a multiple of ${issue.divisor}`;
			case "unrecognized_keys": return `Unrecognized key${issue.keys.length > 1 ? "s" : ""}: ${joinValues(issue.keys, ", ")}`;
			case "invalid_key": return `Invalid key in ${issue.origin}`;
			case "invalid_union":
				if (issue.options && Array.isArray(issue.options) && issue.options.length > 0) return `Invalid discriminator value. Expected ${issue.options.map((o) => `'${o}'`).join(" | ")}`;
				if (issue.inclusive === false) return "Invalid input: more than one option matched";
				return "Invalid input";
			case "invalid_element": return `Invalid value in ${issue.origin}`;
			default: return `Invalid input`;
		}
	};
};
function en_default() {
	return { localeError: error() };
}
//#endregion
//#region node_modules/zod/v4/core/registries.js
var _a;
var $ZodRegistry = class {
	constructor() {
		this._map = /* @__PURE__ */ new WeakMap();
		this._idmap = /* @__PURE__ */ new Map();
	}
	add(schema, ..._meta) {
		const meta = _meta[0];
		this._map.set(schema, meta);
		if (meta && typeof meta === "object" && "id" in meta) this._idmap.set(meta.id, schema);
		return this;
	}
	clear() {
		this._map = /* @__PURE__ */ new WeakMap();
		this._idmap = /* @__PURE__ */ new Map();
		return this;
	}
	remove(schema) {
		const meta = this._map.get(schema);
		if (meta && typeof meta === "object" && "id" in meta) this._idmap.delete(meta.id);
		this._map.delete(schema);
		return this;
	}
	get(schema) {
		const p = schema._zod.parent;
		if (p) {
			const pm = { ...this.get(p) ?? {} };
			delete pm.id;
			const f = {
				...pm,
				...this._map.get(schema)
			};
			return Object.keys(f).length ? f : void 0;
		}
		return this._map.get(schema);
	}
	has(schema) {
		return this._map.has(schema);
	}
};
function registry() {
	return new $ZodRegistry();
}
(_a = globalThis).__zod_globalRegistry ?? (_a.__zod_globalRegistry = registry());
var globalRegistry = globalThis.__zod_globalRegistry;
//#endregion
//#region node_modules/zod/v4/core/api.js
function snapshotChecks(def) {
	if (def.checks) def.checks = [...def.checks];
	return def;
}
/* @__NO_SIDE_EFFECTS__ */
function _string(Class, params) {
	return new Class(snapshotChecks({
		type: "string",
		...normalizeParams(params)
	}));
}
/* @__NO_SIDE_EFFECTS__ */
function _email(Class, params) {
	return new Class({
		type: "string",
		format: "email",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _guid(Class, params) {
	return new Class({
		type: "string",
		format: "guid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _uuid(Class, params) {
	return new Class({
		type: "string",
		format: "uuid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _uuidv4(Class, params) {
	return new Class({
		type: "string",
		format: "uuid",
		check: "string_format",
		abort: false,
		version: "v4",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _uuidv6(Class, params) {
	return new Class({
		type: "string",
		format: "uuid",
		check: "string_format",
		abort: false,
		version: "v6",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _uuidv7(Class, params) {
	return new Class({
		type: "string",
		format: "uuid",
		check: "string_format",
		abort: false,
		version: "v7",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _url(Class, params) {
	return new Class({
		type: "string",
		format: "url",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _emoji(Class, params) {
	return new Class({
		type: "string",
		format: "emoji",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _nanoid(Class, params) {
	return new Class({
		type: "string",
		format: "nanoid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/**
* @deprecated CUID v1 is deprecated by its authors due to information leakage
* (timestamps embedded in the id). Use {@link _cuid2} instead.
* See https://github.com/paralleldrive/cuid.
*/
/* @__NO_SIDE_EFFECTS__ */
function _cuid(Class, params) {
	return new Class({
		type: "string",
		format: "cuid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _cuid2(Class, params) {
	return new Class({
		type: "string",
		format: "cuid2",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _ulid(Class, params) {
	return new Class({
		type: "string",
		format: "ulid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _xid(Class, params) {
	return new Class({
		type: "string",
		format: "xid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _ksuid(Class, params) {
	return new Class({
		type: "string",
		format: "ksuid",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _ipv4(Class, params) {
	return new Class({
		type: "string",
		format: "ipv4",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _ipv6(Class, params) {
	return new Class({
		type: "string",
		format: "ipv6",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _cidrv4(Class, params) {
	return new Class({
		type: "string",
		format: "cidrv4",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _cidrv6(Class, params) {
	return new Class({
		type: "string",
		format: "cidrv6",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _base64(Class, params) {
	return new Class({
		type: "string",
		format: "base64",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _base64url(Class, params) {
	return new Class({
		type: "string",
		format: "base64url",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _e164(Class, params) {
	return new Class({
		type: "string",
		format: "e164",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _jwt(Class, params) {
	return new Class({
		type: "string",
		format: "jwt",
		check: "string_format",
		abort: false,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _isoDateTime(Class, params) {
	return new Class({
		type: "string",
		format: "datetime",
		check: "string_format",
		offset: false,
		local: false,
		precision: null,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _isoDate(Class, params) {
	return new Class({
		type: "string",
		format: "date",
		check: "string_format",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _isoTime(Class, params) {
	return new Class({
		type: "string",
		format: "time",
		check: "string_format",
		precision: null,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _isoDuration(Class, params) {
	return new Class({
		type: "string",
		format: "duration",
		check: "string_format",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _number(Class, params) {
	return new Class(snapshotChecks({
		type: "number",
		checks: [],
		...normalizeParams(params)
	}));
}
/* @__NO_SIDE_EFFECTS__ */
function _int(Class, params) {
	return new Class({
		type: "number",
		check: "number_format",
		abort: false,
		format: "safeint",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _boolean(Class, params) {
	return new Class({
		type: "boolean",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _unknown(Class) {
	return new Class({ type: "unknown" });
}
/* @__NO_SIDE_EFFECTS__ */
function _never(Class, params) {
	return new Class({
		type: "never",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _lt(value, params) {
	return new $ZodCheckLessThan({
		check: "less_than",
		...normalizeParams(params),
		value,
		inclusive: false
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _lte(value, params) {
	return new $ZodCheckLessThan({
		check: "less_than",
		...normalizeParams(params),
		value,
		inclusive: true
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _gt(value, params) {
	return new $ZodCheckGreaterThan({
		check: "greater_than",
		...normalizeParams(params),
		value,
		inclusive: false
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _gte(value, params) {
	return new $ZodCheckGreaterThan({
		check: "greater_than",
		...normalizeParams(params),
		value,
		inclusive: true
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _multipleOf(value, params) {
	return new $ZodCheckMultipleOf({
		check: "multiple_of",
		...normalizeParams(params),
		value
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _maxLength(maximum, params) {
	return new $ZodCheckMaxLength({
		check: "max_length",
		...normalizeParams(params),
		maximum
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _minLength(minimum, params) {
	return new $ZodCheckMinLength({
		check: "min_length",
		...normalizeParams(params),
		minimum
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _length(length, params) {
	return new $ZodCheckLengthEquals({
		check: "length_equals",
		...normalizeParams(params),
		length
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _regex(pattern, params) {
	return new $ZodCheckRegex({
		check: "string_format",
		format: "regex",
		...normalizeParams(params),
		pattern
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _lowercase(params) {
	return new $ZodCheckLowerCase({
		check: "string_format",
		format: "lowercase",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _uppercase(params) {
	return new $ZodCheckUpperCase({
		check: "string_format",
		format: "uppercase",
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _includes(includes, params) {
	return new $ZodCheckIncludes({
		check: "string_format",
		format: "includes",
		...normalizeParams(params),
		includes
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _startsWith(prefix, params) {
	return new $ZodCheckStartsWith({
		check: "string_format",
		format: "starts_with",
		...normalizeParams(params),
		prefix
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _endsWith(suffix, params) {
	return new $ZodCheckEndsWith({
		check: "string_format",
		format: "ends_with",
		...normalizeParams(params),
		suffix
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _overwrite(tx) {
	return new $ZodCheckOverwrite({
		check: "overwrite",
		tx
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _normalize(form) {
	return /* @__PURE__ */ _overwrite((input) => input.normalize(form));
}
/* @__NO_SIDE_EFFECTS__ */
function _trim() {
	return /* @__PURE__ */ _overwrite((input) => input.trim());
}
/* @__NO_SIDE_EFFECTS__ */
function _toLowerCase() {
	return /* @__PURE__ */ _overwrite((input) => input.toLowerCase());
}
/* @__NO_SIDE_EFFECTS__ */
function _toUpperCase() {
	return /* @__PURE__ */ _overwrite((input) => input.toUpperCase());
}
/* @__NO_SIDE_EFFECTS__ */
function _slugify() {
	return /* @__PURE__ */ _overwrite((input) => slugify(input));
}
/* @__NO_SIDE_EFFECTS__ */
function _array(Class, element, params) {
	return new Class({
		type: "array",
		element,
		...normalizeParams(params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _refine(Class, fn, _params) {
	return new Class({
		type: "custom",
		check: "custom",
		fn,
		...normalizeParams(_params)
	});
}
/* @__NO_SIDE_EFFECTS__ */
function _superRefine(fn, params) {
	const ch = /* @__PURE__ */ _check((payload) => {
		payload.addIssue = (issue$2) => {
			if (typeof issue$2 === "string") payload.issues.push(issue(issue$2, payload.value, ch._zod.def));
			else {
				const _issue = issue$2;
				if (_issue.fatal) _issue.continue = false;
				_issue.code ?? (_issue.code = "custom");
				if (!("input" in _issue)) _issue.input = payload.value;
				_issue.inst ?? (_issue.inst = ch);
				_issue.continue ?? (_issue.continue = !ch._zod.def.abort);
				payload.issues.push(issue(_issue));
			}
		};
		return fn(payload.value, payload);
	}, params);
	return ch;
}
/* @__NO_SIDE_EFFECTS__ */
function _check(fn, params) {
	const ch = new $ZodCheck({
		check: "custom",
		...normalizeParams(params)
	});
	ch._zod.check = fn;
	return ch;
}
//#endregion
//#region node_modules/zod/v4/core/to-json-schema.js
function assignProps(target, ...sources) {
	for (const source of sources) for (const key of Reflect.ownKeys(source)) if (Object.prototype.propertyIsEnumerable.call(source, key)) assignProp(target, key, source[key]);
	return target;
}
function initializeContext(params) {
	let target = params?.target ?? "draft-2020-12";
	if (target === "draft-4") target = "draft-04";
	if (target === "draft-7") target = "draft-07";
	return {
		processors: params.processors ?? {},
		metadataRegistry: params?.metadata ?? globalRegistry,
		target,
		unrepresentable: params?.unrepresentable ?? "throw",
		override: params?.override ?? (() => {}),
		io: params?.io ?? "output",
		counter: 0,
		seen: /* @__PURE__ */ new Map(),
		sharedDefsExtractedFor: void 0,
		sharedEmitDoneFor: void 0,
		cycles: params?.cycles ?? "ref",
		reused: params?.reused ?? "inline",
		intersections: [],
		deferred: [],
		external: params?.external ?? void 0
	};
}
/**
* Applies the `unrepresentable` setting at a site that has no JSON Schema equivalent. Throws
* `message` unless the setting (or the handler's return value) says otherwise. Returns `true` if a
* custom JSON Schema was written into `json`, in which case the caller must not write its own.
*/
function handleUnrepresentable(schema, ctx, json, params, message) {
	const result = typeof ctx.unrepresentable === "function" ? ctx.unrepresentable({
		zodSchema: schema,
		path: params.path,
		message
	}) : ctx.unrepresentable;
	if (result === "any") return false;
	if (result === void 0 || result === "throw") throw new Error(message);
	Object.assign(json, result);
	return true;
}
function processSchema(schema, ctx, _params = {
	path: [],
	schemaPath: []
}) {
	var _a;
	const def = schema._zod.def;
	const seen = ctx.seen.get(schema);
	if (seen) {
		seen.count++;
		if (_params.schemaPath.includes(schema)) seen.cycle = _params.path;
		return seen.schema;
	}
	const result = {
		schema: {},
		count: 1,
		cycle: void 0,
		path: _params.path
	};
	ctx.seen.set(schema, result);
	ctx.sharedDefsExtractedFor = void 0;
	ctx.sharedEmitDoneFor = void 0;
	const overrideSchema = schema._zod.toJSONSchema?.();
	if (overrideSchema) result.schema = overrideSchema;
	else {
		const params = {
			..._params,
			schemaPath: [..._params.schemaPath, schema],
			path: _params.path
		};
		if (schema._zod.processJSONSchema) schema._zod.processJSONSchema(ctx, result.schema, params);
		else {
			const _json = result.schema;
			const processor = ctx.processors[def.type];
			if (!processor) throw new Error(`[toJSONSchema]: Non-representable type encountered: ${def.type}`);
			processor(schema, ctx, _json, params);
		}
		const parent = schema._zod.parent;
		if (parent) {
			if (!result.ref) result.ref = parent;
			processSchema(parent, ctx, params);
			ctx.seen.get(parent).isParent = true;
		}
	}
	const meta = ctx.metadataRegistry.get(schema);
	if (meta) assignProps(result.schema, meta);
	if (ctx.io === "input" && isTransforming(schema)) {
		delete result.schema.examples;
		delete result.schema.default;
	}
	if (ctx.io === "input" && "_prefault" in result.schema) (_a = result.schema).default ?? (_a.default = result.schema._prefault);
	delete result.schema._prefault;
	return ctx.seen.get(schema).schema;
}
function encodeJSONPointerSegment(segment) {
	return segment.replace(/~/g, "~0").replace(/\//g, "~1");
}
function extractDefs(ctx, schema) {
	const root = ctx.seen.get(schema);
	if (!root) throw new Error("Unprocessed schema. This is a bug in Zod.");
	if (ctx.external && ctx.sharedDefsExtractedFor === ctx.external) return;
	const idToSchema = /* @__PURE__ */ new Map();
	for (const entry of ctx.seen.entries()) {
		const id = ctx.metadataRegistry.get(entry[0])?.id;
		if (id) {
			const existing = idToSchema.get(id);
			if (existing && existing !== entry[0]) throw new Error(`Duplicate schema id "${id}" detected during JSON Schema conversion. Two different schemas cannot share the same id when converted together.`);
			idToSchema.set(id, entry[0]);
		}
	}
	const makeURI = (entry) => {
		const defsSegment = ctx.target === "draft-2020-12" ? "$defs" : "definitions";
		if (ctx.external) {
			const externalId = ctx.external.registry.get(entry[0])?.id;
			const uriGenerator = ctx.external.uri ?? ((id) => id);
			if (externalId) return { ref: uriGenerator(externalId) };
			const id = entry[1].defId ?? entry[1].schema.id ?? `schema${ctx.counter++}`;
			entry[1].defId = id;
			return {
				defId: id,
				ref: `${uriGenerator("__shared")}#/${defsSegment}/${encodeJSONPointerSegment(id)}`
			};
		}
		const uriPrefix = `#`;
		const defUriPrefix = `${uriPrefix}/${defsSegment}/`;
		if (entry[1] === root && !entry[1].schema.id) return { ref: uriPrefix };
		const defId = entry[1].schema.id ?? `__schema${ctx.counter++}`;
		return {
			defId,
			ref: defUriPrefix + encodeJSONPointerSegment(defId)
		};
	};
	const extractToDef = (entry) => {
		if (entry[1].schema.$ref) return;
		const seen = entry[1];
		const { ref, defId } = makeURI(entry);
		seen.def = { ...seen.schema };
		if (defId) seen.defId = defId;
		const schema = seen.schema;
		for (const key in schema) delete schema[key];
		schema.$ref = ref;
	};
	if (ctx.cycles === "throw") for (const entry of ctx.seen.entries()) {
		const seen = entry[1];
		if (seen.cycle) throw new Error(`Cycle detected: #/${seen.cycle?.join("/")}/<root>

Set the \`cycles\` parameter to \`"ref"\` to resolve cyclical schemas with defs.`);
	}
	for (const entry of ctx.seen.entries()) {
		const seen = entry[1];
		if (schema === entry[0]) {
			extractToDef(entry);
			continue;
		}
		if (ctx.external) {
			const ext = ctx.external.registry.get(entry[0])?.id;
			if (schema !== entry[0] && ext) {
				extractToDef(entry);
				continue;
			}
		}
		if (ctx.metadataRegistry.get(entry[0])?.id) {
			extractToDef(entry);
			continue;
		}
		if (seen.cycle) {
			extractToDef(entry);
			continue;
		}
		if (seen.count > 1) {
			if (ctx.reused === "ref") extractToDef(entry);
		}
	}
	if (ctx.external) ctx.sharedDefsExtractedFor = ctx.external;
}
/** Rewrites `anyOf: [{type: "a"}, {type: "b"}]` to `type: ["a", "b"]`, which every JSON Schema draft treats as equivalent and most consumers render far better for the nullable case. Only branches that are a bare type assertion qualify — anything carrying a constraint, `$ref`, `const` or metadata is left alone. Runs after `flattenRef`, so a branch an override decorated or `$defs` extraction turned into a `$ref` is no longer bare and correctly stays in `anyOf`. `oneOf` is excluded: `integer` and `number` overlap, so "exactly one" and "at least one" are not the same there. OpenAPI 3.0 is excluded: its `type` must be a single string. */
function compactTypeUnion(schema) {
	const options = schema.anyOf;
	if (!Array.isArray(options) || options.length === 0 || schema.type !== void 0) return;
	const types = [];
	for (const option of options) {
		if (!option || typeof option !== "object") return;
		compactTypeUnion(option);
		const keys = Object.keys(option);
		if (keys.length !== 1 || keys[0] !== "type") return;
		const type = option.type;
		for (const member of Array.isArray(type) ? type : [type]) {
			if (typeof member !== "string") return;
			if (!types.includes(member)) types.push(member);
		}
	}
	delete schema.anyOf;
	schema.type = types.length === 1 ? types[0] : types;
}
/** Keywords `foldIntersection` knows how to combine. Anything else — `$ref`, `patternProperties`,
* an annotation like `description` — makes a member unfoldable, so a constraint this does not
* understand leaves the `allOf` alone instead of being silently dropped or misattributed. */
var FOLDABLE_KEYS = new Set([
	"type",
	"properties",
	"required",
	"additionalProperties"
]);
var UNION_KEYS = ["oneOf", "anyOf"];
/** A member's constraint on a key it does not declare itself. A `catchall` states one; `false`, an absent `additionalProperties`, and the empty schema a loose object emits state nothing. */
function undeclaredConstraint(member) {
	const extra = member.additionalProperties;
	if (extra === void 0 || extra === false || typeof extra !== "object" || extra === null) return null;
	return Object.keys(extra).length ? extra : null;
}
/** Combines object members into the single object they describe together, or returns `null` if any of them carries a keyword outside {@link FOLDABLE_KEYS}. */
function foldObjects(members) {
	const objects = [];
	for (const member of members) {
		if (typeof member !== "object" || member.type !== "object") return null;
		for (const key in member) if (!FOLDABLE_KEYS.has(key)) return null;
		objects.push(member);
	}
	const properties = {};
	const required = /* @__PURE__ */ new Set();
	for (const object of objects) {
		for (const key in object.properties) {
			if (Object.prototype.hasOwnProperty.call(properties, key)) continue;
			const parts = [];
			for (const other of objects) {
				const part = other.properties?.[key] ?? undeclaredConstraint(other);
				if (part === null || part === void 0) continue;
				if (!parts.some((seen) => JSON.stringify(seen) === JSON.stringify(part))) parts.push(part);
			}
			assignProp(properties, key, parts.length === 1 ? parts[0] : foldObjects(parts) ?? { allOf: parts });
		}
		for (const key of object.required ?? []) required.add(key);
	}
	const folded = {
		type: "object",
		properties
	};
	if (required.size) folded.required = [...required];
	if (objects.every((object) => object.additionalProperties === false)) folded.additionalProperties = false;
	else {
		const constraints = [];
		for (const object of objects) {
			const constraint = undeclaredConstraint(object);
			if (constraint && !constraints.some((seen) => JSON.stringify(seen) === JSON.stringify(constraint))) constraints.push(constraint);
		}
		if (constraints.length === 1) folded.additionalProperties = constraints[0];
		else if (constraints.length > 1) folded.additionalProperties = { allOf: constraints };
	}
	return folded;
}
/** `additionalProperties` in an `allOf` member sees only that member's own `properties`, so two
* closed object members reject each other's keys and the schema validates nothing. Zod's parser
* pools the key sets instead — `handleIntersectionResults` reports a key as unrecognized only when
* *every* side rejects it — so the emitted schema has to pool them too, and folding the members
* into one object is the encoding that says so on every target.
*
* This runs from `finalize`, after `extractDefs`, which is what keeps it clear of the `$ref`
* machinery: a member extracted into `$defs` is already a `$ref` by now and declines to fold, so it
* keeps its reference and its own closedness rather than being inlined as a stale copy. */
function foldIntersection(json) {
	const allOf = json.allOf;
	if (!Array.isArray(allOf) || allOf.length < 2) return;
	for (const key of FOLDABLE_KEYS) if (key in json) return;
	const unions = allOf.filter((m) => UNION_KEYS.some((k) => Array.isArray(m[k])));
	let folded = null;
	if (!unions.length) folded = foldObjects(allOf);
	else {
		const union = unions[0];
		const keyword = UNION_KEYS.find((k) => Array.isArray(union[k]));
		if (Object.keys(union).length !== 1) return;
		const rest = allOf.filter((m) => m !== union);
		const branches = union[keyword].map((branch) => foldObjects([...rest, branch]));
		if (branches.some((b) => !b)) return;
		folded = { [keyword]: branches };
	}
	if (!folded) return;
	delete json.allOf;
	assignProps(json, folded);
}
function finalize(ctx, schema) {
	const root = ctx.seen.get(schema);
	if (!root) throw new Error("Unprocessed schema. This is a bug in Zod.");
	const flattenRef = (zodSchema) => {
		const seen = ctx.seen.get(zodSchema);
		if (seen.ref === null) return;
		const schema = seen.def ?? seen.schema;
		const _cached = { ...schema };
		const ref = seen.ref;
		seen.ref = null;
		if (ref) {
			flattenRef(ref);
			const refSeen = ctx.seen.get(ref);
			const refSchema = refSeen.schema;
			if (refSchema.$ref && (ctx.target === "draft-07" || ctx.target === "draft-04" || ctx.target === "openapi-3.0")) {
				schema.allOf = schema.allOf ?? [];
				schema.allOf.push(refSchema);
			} else assignProps(schema, refSchema);
			assignProps(schema, _cached);
			if (zodSchema._zod.parent === ref) for (const key in schema) {
				if (key === "$ref" || key === "allOf") continue;
				if (!(key in _cached)) delete schema[key];
			}
			if (refSchema.$ref && refSeen.def) for (const key in schema) {
				if (key === "$ref" || key === "allOf") continue;
				if (key in refSeen.def && JSON.stringify(schema[key]) === JSON.stringify(refSeen.def[key])) delete schema[key];
			}
		}
		const parent = zodSchema._zod.parent;
		if (parent && parent !== ref) {
			flattenRef(parent);
			const parentSeen = ctx.seen.get(parent);
			if (parentSeen?.schema.$ref) {
				schema.$ref = parentSeen.schema.$ref;
				if (parentSeen.def) for (const key in schema) {
					if (key === "$ref" || key === "allOf") continue;
					if (key in parentSeen.def && JSON.stringify(schema[key]) === JSON.stringify(parentSeen.def[key])) delete schema[key];
				}
			}
		}
		ctx.override({
			zodSchema,
			jsonSchema: schema,
			path: seen.path ?? []
		});
	};
	if (!ctx.external || ctx.sharedEmitDoneFor !== ctx.external) {
		for (const entry of [...ctx.seen.entries()].reverse()) flattenRef(entry[0]);
		if (ctx.target !== "openapi-3.0") for (const entry of ctx.seen.entries()) compactTypeUnion(entry[1].def ?? entry[1].schema);
		for (const rewrite of ctx.deferred) rewrite();
		if (ctx.intersections.length) {
			const carriers = /* @__PURE__ */ new Map();
			for (const seen of ctx.seen.values()) for (const json of [seen.schema, seen.def]) {
				const allOf = json?.allOf;
				if (!Array.isArray(allOf)) continue;
				const existing = carriers.get(allOf);
				if (existing) existing.push(json);
				else carriers.set(allOf, [json]);
			}
			for (const allOf of ctx.intersections) for (const json of carriers.get(allOf) ?? []) foldIntersection(json);
		}
	}
	const result = {};
	if (ctx.target === "draft-2020-12") result.$schema = "https://json-schema.org/draft/2020-12/schema";
	else if (ctx.target === "draft-07") result.$schema = "http://json-schema.org/draft-07/schema#";
	else if (ctx.target === "draft-04") result.$schema = "http://json-schema.org/draft-04/schema#";
	else if (ctx.target === "openapi-3.0") {}
	if (ctx.external?.uri) {
		const id = ctx.external.registry.get(schema)?.id;
		if (!id) throw new Error("Schema is missing an `id` property");
		result.$id = ctx.external.uri(id);
	}
	assignProps(result, root.defId ? root.schema : root.def ?? root.schema);
	const rootMetaId = ctx.metadataRegistry.get(schema)?.id;
	if (rootMetaId !== void 0 && result.id === rootMetaId) delete result.id;
	const defs = ctx.external?.defs ?? {};
	if (!ctx.external || ctx.sharedEmitDoneFor !== ctx.external) for (const entry of ctx.seen.entries()) {
		const seen = entry[1];
		if (seen.def && seen.defId) {
			if (seen.def.id === seen.defId) delete seen.def.id;
			assignProp(defs, seen.defId, seen.def);
		}
	}
	if (ctx.external) ctx.sharedEmitDoneFor = ctx.external;
	if (ctx.external) {} else if (Object.keys(defs).length > 0) if (ctx.target === "draft-2020-12") result.$defs = defs;
	else result.definitions = defs;
	try {
		const finalized = JSON.parse(JSON.stringify(result));
		Object.defineProperty(finalized, "~standard", {
			value: {
				...schema["~standard"],
				jsonSchema: {
					input: createStandardJSONSchemaMethod(schema, "input", ctx.processors),
					output: createStandardJSONSchemaMethod(schema, "output", ctx.processors)
				}
			},
			enumerable: false,
			writable: false
		});
		return finalized;
	} catch (_err) {
		throw new Error("Error converting schema to JSON.");
	}
}
function isTransforming(_schema, _ctx) {
	const ctx = _ctx ?? { seen: /* @__PURE__ */ new Set() };
	if (ctx.seen.has(_schema)) return false;
	ctx.seen.add(_schema);
	const def = _schema._zod.def;
	if (def.type === "transform") return true;
	if (def.type === "array") return isTransforming(def.element, ctx);
	if (def.type === "set") return isTransforming(def.valueType, ctx);
	if (def.type === "lazy") return isTransforming(def.getter(), ctx);
	if (def.type === "promise" || def.type === "optional" || def.type === "nonoptional" || def.type === "nullable" || def.type === "readonly" || def.type === "default" || def.type === "prefault" || def.type === "catch") return isTransforming(def.innerType, ctx);
	if (def.type === "intersection") return isTransforming(def.left, ctx) || isTransforming(def.right, ctx);
	if (def.type === "record" || def.type === "map") return isTransforming(def.keyType, ctx) || isTransforming(def.valueType, ctx);
	if (def.type === "pipe") {
		if (_schema._zod.traits.has("$ZodCodec")) return true;
		return isTransforming(def.in, ctx) || isTransforming(def.out, ctx);
	}
	if (def.type === "object") {
		for (const key in def.shape) if (isTransforming(def.shape[key], ctx)) return true;
		return false;
	}
	if (def.type === "union") {
		for (const option of def.options) if (isTransforming(option, ctx)) return true;
		return false;
	}
	if (def.type === "tuple") {
		for (const item of def.items) if (isTransforming(item, ctx)) return true;
		if (def.rest && isTransforming(def.rest, ctx)) return true;
		return false;
	}
	return false;
}
/**
* Creates a toJSONSchema method for a schema instance.
* This encapsulates the logic of initializing context, processing, extracting defs, and finalizing.
*/
var createToJSONSchemaMethod = (schema, processors = {}) => (params) => {
	const ctx = initializeContext({
		...params,
		processors
	});
	processSchema(schema, ctx);
	extractDefs(ctx, schema);
	return finalize(ctx, schema);
};
var createStandardJSONSchemaMethod = (schema, io, processors = {}) => (params) => {
	const { libraryOptions, target } = params ?? {};
	const ctx = initializeContext({
		...libraryOptions ?? {},
		target,
		io,
		processors
	});
	processSchema(schema, ctx);
	extractDefs(ctx, schema);
	return finalize(ctx, schema);
};
//#endregion
//#region node_modules/zod/v4/core/json-schema-processors.js
var narrowMin = (agg, key, value) => {
	if (agg[key] === void 0 || value > agg[key]) agg[key] = value;
};
var narrowMax = (agg, key, value) => {
	if (agg[key] === void 0 || value < agg[key]) agg[key] = value;
};
var narrowBoth = (agg, value) => {
	narrowMin(agg, "minimum", value);
	narrowMax(agg, "maximum", value);
};
var addDivisor = (agg, value) => {
	agg.multipleOf ?? (agg.multipleOf = []);
	if (!agg.multipleOf.includes(value)) agg.multipleOf.push(value);
};
var addPattern = (agg, pattern) => {
	agg.patterns ?? (agg.patterns = /* @__PURE__ */ new Set());
	agg.patterns.add(pattern);
};
var intersectMime = (agg, mime) => {
	agg.mime = agg.mime ? agg.mime.filter((m) => mime.includes(m)) : [...mime];
};
var setFormat = (agg, format) => {
	agg.format = format;
	if (format.includes("int")) agg.isInt = true;
};
var minContributor = (agg, def) => narrowMin(agg, "minimum", def.minimum);
var maxContributor = (agg, def) => narrowMax(agg, "maximum", def.maximum);
var formatContributor = (ranges) => (agg, def) => {
	setFormat(agg, def.format);
	const [minimum, maximum] = ranges[def.format];
	narrowMin(agg, "minimum", minimum);
	narrowMax(agg, "maximum", maximum);
};
var contributors = {
	greater_than: (agg, def) => narrowMin(agg, def.inclusive ? "minimum" : "exclusiveMinimum", def.value),
	less_than: (agg, def) => narrowMax(agg, def.inclusive ? "maximum" : "exclusiveMaximum", def.value),
	multiple_of: (agg, def) => addDivisor(agg, def.value),
	number_format: formatContributor(NUMBER_FORMAT_RANGES),
	bigint_format: formatContributor(BIGINT_FORMAT_RANGES),
	min_length: minContributor,
	max_length: maxContributor,
	length_equals: (agg, def) => narrowBoth(agg, def.length),
	min_size: minContributor,
	max_size: maxContributor,
	size_equals: (agg, def) => narrowBoth(agg, def.size),
	string_format: (agg, def) => {
		setFormat(agg, def.format);
		if (def.pattern) addPattern(agg, def.pattern);
		if (def.format === "base64" || def.format === "base64url") agg.contentEncoding = def.format;
		if (def.local || def.precision === -1) agg.laxFormat = true;
	},
	mime_type: (agg, def) => intersectMime(agg, def.mime)
};
function aggregateChecks(schema) {
	const agg = {};
	const def = schema._zod.def;
	const list = schema._zod.traits.has("$ZodCheck") ? [schema, ...def.checks ?? []] : def.checks ?? [];
	for (const ch of list) contributors[ch._zod.def.check]?.(agg, ch._zod.def);
	const bag = schema._zod.bag;
	if (bag.minimum !== void 0) narrowMin(agg, "minimum", bag.minimum);
	if (bag.exclusiveMinimum !== void 0) narrowMin(agg, "exclusiveMinimum", bag.exclusiveMinimum);
	if (bag.maximum !== void 0) narrowMax(agg, "maximum", bag.maximum);
	if (bag.exclusiveMaximum !== void 0) narrowMax(agg, "exclusiveMaximum", bag.exclusiveMaximum);
	if (bag.multipleOf !== void 0) addDivisor(agg, bag.multipleOf);
	if (bag.format !== void 0) {
		agg.format ?? (agg.format = bag.format);
		if (bag.format.includes("int")) agg.isInt = true;
	}
	if (bag.mime) intersectMime(agg, bag.mime);
	for (const pattern of bag.patterns ?? []) addPattern(agg, pattern);
	return agg;
}
var formatMap = {
	guid: "uuid",
	url: "uri",
	datetime: "date-time",
	json_string: "json-string",
	regex: ""
};
var exactPatterns = new Map([[base64Charset, base64], [base64urlCharset, base64url]]);
var exactPattern = (p) => exactPatterns.get(p) ?? p;
var stringProcessor = (schema, ctx, _json, _params) => {
	const json = _json;
	json.type = "string";
	const { minimum, maximum, format, patterns, contentEncoding, laxFormat } = aggregateChecks(schema);
	if (typeof minimum === "number") json.minLength = minimum;
	if (typeof maximum === "number") json.maxLength = maximum;
	if (format) {
		json.format = formatMap[format] ?? format;
		if (json.format === "") delete json.format;
		if (format === "time" || laxFormat) delete json.format;
	}
	if (contentEncoding) json.contentEncoding = contentEncoding;
	if (patterns && patterns.size > 0) {
		const patternList = [...patterns].map(exactPattern);
		if (patternList.length === 1) json.pattern = patternList[0].source;
		else if (patternList.length > 1) json.allOf = [...patternList.map((regex) => ({
			...ctx.target === "draft-07" || ctx.target === "draft-04" || ctx.target === "openapi-3.0" ? { type: "string" } : {},
			pattern: regex.source
		}))];
	}
};
var numberProcessor = (schema, ctx, _json, params) => {
	const json = _json;
	const { minimum, maximum, multipleOf, exclusiveMaximum, exclusiveMinimum, isInt } = aggregateChecks(schema);
	json.type = isInt ? "integer" : "number";
	const exMin = typeof exclusiveMinimum === "number" && exclusiveMinimum >= (minimum ?? Number.NEGATIVE_INFINITY);
	const exMax = typeof exclusiveMaximum === "number" && exclusiveMaximum <= (maximum ?? Number.POSITIVE_INFINITY);
	const legacy = ctx.target === "draft-04" || ctx.target === "openapi-3.0";
	if (exMin) if (legacy) {
		json.minimum = exclusiveMinimum;
		json.exclusiveMinimum = true;
	} else json.exclusiveMinimum = exclusiveMinimum;
	else if (typeof minimum === "number") json.minimum = minimum;
	if (exMax) if (legacy) {
		json.maximum = exclusiveMaximum;
		json.exclusiveMaximum = true;
	} else json.exclusiveMaximum = exclusiveMaximum;
	else if (typeof maximum === "number") json.maximum = maximum;
	if (multipleOf) {
		const divisors = /* @__PURE__ */ new Set();
		for (const divisor of multipleOf) if (Number.isFinite(divisor) && divisor !== 0) divisors.add(Math.abs(divisor));
		else handleUnrepresentable(schema, ctx, json, params, `A multipleOf divisor of ${divisor} cannot be represented in JSON Schema`);
		const [first, ...rest] = divisors;
		if (first !== void 0) json.multipleOf = first;
		if (rest.length) json.allOf = [...json.allOf ?? [], ...rest.map((m) => ({ multipleOf: m }))];
	}
};
var booleanProcessor = (_schema, _ctx, json, _params) => {
	json.type = "boolean";
};
var bigintProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "BigInt cannot be represented in JSON Schema");
};
var symbolProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Symbols cannot be represented in JSON Schema");
};
var nullProcessor = (_schema, ctx, json, _params) => {
	if (ctx.target === "openapi-3.0") {
		json.type = "string";
		json.nullable = true;
		json.enum = [null];
	} else json.type = "null";
};
var undefinedProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Undefined cannot be represented in JSON Schema");
};
var voidProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Void cannot be represented in JSON Schema");
};
var neverProcessor = (_schema, _ctx, json, _params) => {
	json.not = {};
};
var anyProcessor = (_schema, _ctx, _json, _params) => {};
var unknownProcessor = (_schema, _ctx, _json, _params) => {};
var dateProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Date cannot be represented in JSON Schema");
};
var enumProcessor = (schema, _ctx, json, _params) => {
	const def = schema._zod.def;
	const values = getEnumValues(def.entries);
	if (values.length === 0) {
		json.not = {};
		return;
	}
	if (values.every((v) => typeof v === "number")) json.type = "number";
	if (values.every((v) => typeof v === "string")) json.type = "string";
	json.enum = values;
};
var literalProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	if (def.values.length === 0) {
		json.not = {};
		return;
	}
	const vals = [];
	for (const val of def.values) if (val === void 0) {
		if (handleUnrepresentable(schema, ctx, json, params, "Literal `undefined` cannot be represented in JSON Schema")) return;
	} else if (typeof val === "bigint") {
		if (handleUnrepresentable(schema, ctx, json, params, "BigInt literals cannot be represented in JSON Schema")) return;
		vals.push(Number(val));
	} else vals.push(val);
	if (vals.length === 0) {} else if (vals.length === 1) {
		const val = vals[0];
		json.type = val === null ? "null" : typeof val;
		if (ctx.target === "draft-04" || ctx.target === "openapi-3.0") json.enum = [val];
		else json.const = val;
	} else {
		if (vals.every((v) => typeof v === "number")) json.type = "number";
		if (vals.every((v) => typeof v === "string")) json.type = "string";
		if (vals.every((v) => typeof v === "boolean")) json.type = "boolean";
		if (vals.every((v) => v === null)) json.type = "null";
		json.enum = vals;
	}
};
var nanProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "NaN cannot be represented in JSON Schema");
};
var templateLiteralProcessor = (schema, _ctx, json, _params) => {
	const _json = json;
	const pattern = schema._zod.pattern;
	if (!pattern) throw new Error("Pattern not found in template literal");
	_json.type = "string";
	_json.pattern = pattern.source;
};
var fileProcessor = (schema, _ctx, json, _params) => {
	const _json = json;
	_json.type = "string";
	_json.format = "binary";
	_json.contentEncoding = "binary";
	const { minimum, maximum, mime } = aggregateChecks(schema);
	if (minimum !== void 0) _json.minLength = minimum;
	if (maximum !== void 0) _json.maxLength = maximum;
	if (!mime) return;
	if (mime.length === 0) _json.not = {};
	else if (mime.length === 1) _json.contentMediaType = mime[0];
	else _json.anyOf = mime.map((m) => ({ contentMediaType: m }));
};
var successProcessor = (_schema, _ctx, json, _params) => {
	json.type = "boolean";
};
var customProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Custom types cannot be represented in JSON Schema");
};
var functionProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Function types cannot be represented in JSON Schema");
};
var transformProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Transforms cannot be represented in JSON Schema");
};
var mapProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Map cannot be represented in JSON Schema");
};
var setProcessor = (schema, ctx, json, params) => {
	handleUnrepresentable(schema, ctx, json, params, "Set cannot be represented in JSON Schema");
};
var arrayProcessor = (schema, ctx, _json, params) => {
	const json = _json;
	const def = schema._zod.def;
	const { minimum, maximum } = aggregateChecks(schema);
	if (typeof minimum === "number") json.minItems = minimum;
	if (typeof maximum === "number") json.maxItems = maximum;
	json.type = "array";
	json.items = processSchema(def.element, ctx, {
		...params,
		path: [...params.path, "items"]
	});
};
function inputOptin(schema) {
	const def = schema._zod.def;
	if (def.type === "pipe" && def.in._zod.traits.has("$ZodTransform")) return inputOptin(def.out);
	if (def.type === "catch") return inputOptin(def.innerType);
	return schema._zod.optin;
}
var objectProcessor = (schema, ctx, _json, params) => {
	const json = _json;
	const def = schema._zod.def;
	const shape = def.shape;
	if (Object.getOwnPropertySymbols(shape).length && handleUnrepresentable(schema, ctx, json, params, "Symbol keys cannot be represented in JSON Schema")) return;
	json.type = "object";
	json.properties = {};
	for (const key in shape) assignProp(json.properties, key, processSchema(shape[key], ctx, {
		...params,
		path: [
			...params.path,
			"properties",
			key
		]
	}));
	const requiredKeys = [];
	for (const key of Object.keys(shape)) {
		const field = def.shape[key];
		if (ctx.io === "input" ? inputOptin(field) === void 0 : field._zod.optout === void 0) requiredKeys.push(key);
	}
	if (requiredKeys.length > 0) json.required = requiredKeys;
	if (def.catchall?._zod.def.type === "never") json.additionalProperties = false;
	else if (!def.catchall) {
		if (ctx.io === "output") json.additionalProperties = false;
	} else if (def.catchall) json.additionalProperties = processSchema(def.catchall, ctx, {
		...params,
		path: [...params.path, "additionalProperties"]
	});
};
var unionProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	const isExclusive = def.inclusive === false;
	const options = def.options.map((x, i) => processSchema(x, ctx, {
		...params,
		path: [
			...params.path,
			isExclusive ? "oneOf" : "anyOf",
			i
		]
	}));
	if (isExclusive) json.oneOf = options;
	else json.anyOf = options;
};
var intersectionProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	const a = processSchema(def.left, ctx, {
		...params,
		path: [
			...params.path,
			"allOf",
			0
		]
	});
	const b = processSchema(def.right, ctx, {
		...params,
		path: [
			...params.path,
			"allOf",
			1
		]
	});
	const isSimpleIntersection = (val) => "allOf" in val && Object.keys(val).length === 1;
	const allOf = [...isSimpleIntersection(a) ? a.allOf : [a], ...isSimpleIntersection(b) ? b.allOf : [b]];
	json.allOf = allOf;
	ctx.intersections.push(allOf);
};
var tupleProcessor = (schema, ctx, _json, params) => {
	const json = _json;
	const def = schema._zod.def;
	json.type = "array";
	const prefixPath = ctx.target === "draft-2020-12" ? "prefixItems" : "items";
	const restPath = ctx.target === "draft-2020-12" ? "items" : ctx.target === "openapi-3.0" ? "items" : "additionalItems";
	const prefixItems = def.items.map((x, i) => processSchema(x, ctx, {
		...params,
		path: [
			...params.path,
			prefixPath,
			i
		]
	}));
	const rest = def.rest ? processSchema(def.rest, ctx, {
		...params,
		path: [
			...params.path,
			restPath,
			...ctx.target === "openapi-3.0" ? [def.items.length] : []
		]
	}) : null;
	let minItems = def.items.length;
	while (minItems > 0) {
		const item = def.items[minItems - 1];
		if (!(ctx.io === "input" ? inputOptin(item) !== void 0 : item._zod.optout === "optional")) break;
		minItems--;
	}
	const maxItems = def.items.length;
	const isClosed = !def.rest;
	if (ctx.target === "draft-2020-12") {
		json.prefixItems = prefixItems;
		if (isClosed) json.items = false;
		else if (rest) json.items = rest;
		if (minItems > 0) json.minItems = minItems;
		if (isClosed) json.maxItems = maxItems;
	} else if (ctx.target === "openapi-3.0") {
		json.items = { anyOf: prefixItems };
		if (rest) json.items.anyOf.push(rest);
		if (minItems > 0) json.minItems = minItems;
		if (isClosed) json.maxItems = maxItems;
	} else {
		json.items = prefixItems;
		if (isClosed) json.additionalItems = false;
		else if (rest) json.additionalItems = rest;
		if (minItems > 0) json.minItems = minItems;
		if (isClosed) json.maxItems = maxItems;
	}
	const { minimum, maximum } = aggregateChecks(schema);
	if (typeof minimum === "number") json.minItems = minimum;
	if (typeof maximum === "number") json.maxItems = maximum;
};
/** JSON object keys are always strings, so a numeric record key schema is re-expressed over the
* numeric-string form the record parser matches. Deferred to `finalize`, after the flatten: a key
* behind a wrapper only carries its own `type` before then, and a union key only has its branches.
*
* A numeric bound cannot apply to a property name, so `minimum` and its siblings are dropped rather
* than carried over: keeping them beside `type: "string"` reproduces the match-nothing schema this
* exists to fix. A key that carries one therefore emits wider than the record parses — `z.record(z.number().min(5), V)`
* accepts `"3"` — which is the deliberate trade, since throwing on it would reject an ordinary schema
* outright. */
function stringifyKeyNames(bySchema, json, visited) {
	if (json.$ref) {
		if (visited.has(json)) return json;
		visited.add(json);
		const def = bySchema.get(json)?.def;
		if (!def) return json;
		const inlined = stringifyKeyNames(bySchema, def, visited);
		return inlined === def ? json : inlined;
	}
	for (const keyword of ["anyOf", "oneOf"]) {
		const branches = json[keyword];
		if (!Array.isArray(branches)) continue;
		const mapped = branches.map((branch) => stringifyKeyNames(bySchema, branch, visited));
		if (mapped.some((branch, i) => branch !== branches[i])) json = {
			...json,
			[keyword]: mapped
		};
	}
	const types = Array.isArray(json.type) ? json.type : [json.type];
	const numericType = !types.includes("string") && types.some((t) => t === "number" || t === "integer");
	const values = json.enum ?? (json.const !== void 0 ? [json.const] : void 0);
	if (!numericType && !values?.some((v) => typeof v === "number")) return json;
	const { minimum, maximum, exclusiveMinimum, exclusiveMaximum, multipleOf, format, id, ...rest } = json;
	if (rest.enum) rest.enum = rest.enum.map((v) => typeof v === "number" ? String(v) : v);
	else if (typeof rest.const === "number") rest.const = String(rest.const);
	if (!numericType) return rest;
	rest.type = "string";
	if (!values) rest.pattern = (types.includes("number") ? number$1 : integer).source;
	return rest;
}
/** Every record of one conversion, so the carriers are found in a single pass rather than once per record. */
var pendingRecords = /* @__PURE__ */ new WeakMap();
function rewriteKeyNames(ctx) {
	const bySchema = /* @__PURE__ */ new Map();
	for (const entry of ctx.seen.values()) if (entry.def && !bySchema.has(entry.schema)) bySchema.set(entry.schema, entry);
	const rewrites = /* @__PURE__ */ new Map();
	for (const record of pendingRecords.get(ctx) ?? []) {
		const seen = ctx.seen.get(record);
		const names = (seen?.def ?? seen?.schema)?.propertyNames;
		if (!names || names === true || rewrites.has(names)) continue;
		const rewritten = stringifyKeyNames(bySchema, names, /* @__PURE__ */ new Set());
		if (rewritten !== names) rewrites.set(names, rewritten);
	}
	if (!rewrites.size) return;
	for (const entry of ctx.seen.values()) for (const carrier of [entry.schema, entry.def]) {
		const rewritten = carrier && rewrites.get(carrier.propertyNames);
		if (rewritten) carrier.propertyNames = rewritten;
	}
}
var recordProcessor = (schema, ctx, _json, params) => {
	const json = _json;
	const def = schema._zod.def;
	json.type = "object";
	const keyType = def.keyType;
	const patterns = aggregateChecks(keyType).patterns;
	if (def.mode === "loose" && patterns && patterns.size > 0) {
		const valueSchema = processSchema(def.valueType, ctx, {
			...params,
			path: [
				...params.path,
				"patternProperties",
				"*"
			]
		});
		json.patternProperties = {};
		for (const pattern of patterns) assignProp(json.patternProperties, exactPattern(pattern).source, valueSchema);
	} else {
		if (ctx.target === "draft-07" || ctx.target === "draft-2020-12") {
			json.propertyNames = processSchema(def.keyType, ctx, {
				...params,
				path: [...params.path, "propertyNames"]
			});
			let pending = pendingRecords.get(ctx);
			if (!pending) {
				pending = [];
				pendingRecords.set(ctx, pending);
				ctx.deferred.push(() => rewriteKeyNames(ctx));
			}
			pending.push(schema);
		}
		json.additionalProperties = processSchema(def.valueType, ctx, {
			...params,
			path: [...params.path, "additionalProperties"]
		});
	}
	const keyValues = keyType._zod.values;
	const omittableOnInput = ctx.io === "input" && inputOptin(def.valueType) !== void 0;
	if (keyValues && !def.partial && !omittableOnInput) {
		const validKeyValues = [...keyValues].filter((v) => typeof v === "string" || typeof v === "number");
		if (validKeyValues.length > 0) json.required = validKeyValues.map(String);
	}
};
var nullableProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	const inner = processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	if (ctx.target === "openapi-3.0") {
		seen.ref = def.innerType;
		json.nullable = true;
	} else json.anyOf = [inner, { type: "null" }];
};
var nonoptionalProcessor = (schema, ctx, _json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
};
/** Round-trips a default value through JSON so the emitted schema is guaranteed to be valid JSON.
* A BigInt has no reliable encoding, so it goes through `unrepresentable` like any other
* unrepresentable value. Returns a sentinel when the caller must not write a default of its own. */
var UNREPRESENTABLE_DEFAULT = Symbol();
function serializeDefaultValue(value, schema, ctx, json, params) {
	let unrepresentable = false;
	const serialized = JSON.stringify(value, (_, val) => {
		if (typeof val !== "bigint") return val;
		unrepresentable = true;
		return null;
	});
	if (!unrepresentable) return JSON.parse(serialized);
	handleUnrepresentable(schema, ctx, json, params, "BigInt defaults cannot be represented in JSON Schema");
	return UNREPRESENTABLE_DEFAULT;
}
var defaultProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
	const value = serializeDefaultValue(def.defaultValue, schema, ctx, json, params);
	if (value !== UNREPRESENTABLE_DEFAULT) json.default = value;
};
var prefaultProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
	if (ctx.io !== "input") return;
	const value = serializeDefaultValue(def.defaultValue, schema, ctx, json, params);
	if (value !== UNREPRESENTABLE_DEFAULT) json._prefault = value;
};
var catchProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
	let catchValue;
	try {
		catchValue = def.catchValue(void 0);
	} catch {
		handleUnrepresentable(schema, ctx, json, params, "Dynamic catch values are not supported in JSON Schema");
		return;
	}
	json.default = catchValue;
};
var pipeProcessor = (schema, ctx, _json, params) => {
	const def = schema._zod.def;
	const inIsTransform = def.in._zod.traits.has("$ZodTransform");
	const innerType = ctx.io === "input" ? inIsTransform ? def.out : def.in : def.out;
	processSchema(innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = innerType;
};
var readonlyProcessor = (schema, ctx, json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
	json.readOnly = true;
};
var promiseProcessor = (schema, ctx, _json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
};
var optionalProcessor = (schema, ctx, _json, params) => {
	const def = schema._zod.def;
	processSchema(def.innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = def.innerType;
};
var lazyProcessor = (schema, ctx, _json, params) => {
	const innerType = schema._zod.innerType;
	processSchema(innerType, ctx, params);
	const seen = ctx.seen.get(schema);
	seen.ref = innerType;
};
var allProcessors = {
	string: stringProcessor,
	number: numberProcessor,
	boolean: booleanProcessor,
	bigint: bigintProcessor,
	symbol: symbolProcessor,
	null: nullProcessor,
	undefined: undefinedProcessor,
	void: voidProcessor,
	never: neverProcessor,
	any: anyProcessor,
	unknown: unknownProcessor,
	date: dateProcessor,
	enum: enumProcessor,
	literal: literalProcessor,
	nan: nanProcessor,
	template_literal: templateLiteralProcessor,
	file: fileProcessor,
	success: successProcessor,
	custom: customProcessor,
	function: functionProcessor,
	transform: transformProcessor,
	map: mapProcessor,
	set: setProcessor,
	array: arrayProcessor,
	object: objectProcessor,
	union: unionProcessor,
	intersection: intersectionProcessor,
	tuple: tupleProcessor,
	record: recordProcessor,
	nullable: nullableProcessor,
	nonoptional: nonoptionalProcessor,
	default: defaultProcessor,
	prefault: prefaultProcessor,
	catch: catchProcessor,
	pipe: pipeProcessor,
	readonly: readonlyProcessor,
	promise: promiseProcessor,
	optional: optionalProcessor,
	lazy: lazyProcessor
};
function toJSONSchema(input, params) {
	if ("_idmap" in input) {
		const registry = input;
		const ctx = initializeContext({
			...params,
			processors: allProcessors
		});
		const defs = {};
		for (const entry of registry._idmap.entries()) {
			const [_, schema] = entry;
			processSchema(schema, ctx);
		}
		const schemas = {};
		ctx.external = {
			registry,
			uri: params?.uri,
			defs
		};
		for (const entry of registry._idmap.entries()) {
			const [key, schema] = entry;
			extractDefs(ctx, schema);
			assignProp(schemas, key, finalize(ctx, schema));
		}
		if (Object.keys(defs).length > 0) schemas.__shared = { [ctx.target === "draft-2020-12" ? "$defs" : "definitions"]: defs };
		return { schemas };
	}
	const ctx = initializeContext({
		...params,
		processors: allProcessors
	});
	processSchema(input, ctx);
	extractDefs(ctx, input);
	return finalize(ctx, input);
}
//#endregion
//#region node_modules/zod/v4/classic/errors.js
var _installedErrorProtos = /* @__PURE__ */ new WeakSet([Object.prototype, Error.prototype]);
function _lazyMethod(proto, key, make) {
	Object.defineProperty(proto, key, {
		configurable: true,
		enumerable: false,
		get() {
			const value = make(this);
			Object.defineProperty(this, key, {
				value,
				configurable: true,
				writable: true
			});
			return value;
		},
		set(value) {
			Object.defineProperty(this, key, {
				value,
				configurable: true,
				writable: true
			});
		}
	});
}
var initializer = (inst, issues) => {
	$ZodError.init(inst, issues);
	inst.name = "ZodError";
	const proto = Object.getPrototypeOf(inst);
	if (_installedErrorProtos.has(proto)) return;
	_installedErrorProtos.add(proto);
	_lazyMethod(proto, "format", (self) => (mapper) => formatError(self, mapper));
	_lazyMethod(proto, "flatten", (self) => (mapper) => flattenError(self, mapper));
	_lazyMethod(proto, "addIssue", (self) => (issue) => {
		self.issues.push(issue);
		self.message = JSON.stringify(self.issues, jsonStringifyReplacer, 2);
	});
	_lazyMethod(proto, "addIssues", (self) => (issues) => {
		self.issues.push(...issues);
		self.message = JSON.stringify(self.issues, jsonStringifyReplacer, 2);
	});
	Object.defineProperty(proto, "isEmpty", {
		configurable: true,
		enumerable: false,
		get() {
			return this.issues.length === 0;
		}
	});
};
var ZodError = /* @__PURE__ */ $constructor("ZodError", initializer);
var ZodRealError = /* @__PURE__ */ $constructor("ZodError", initializer, void 0, { Parent: Error });
//#endregion
//#region node_modules/zod/v4/classic/parse.js
var parse = /* @__PURE__ */ _parse(ZodRealError);
var parseAsync = /* @__PURE__ */ _parseAsync(ZodRealError);
var safeParse = /* @__PURE__ */ _safeParse(ZodRealError);
var safeParseAsync = /* @__PURE__ */ _safeParseAsync(ZodRealError);
var encode = /* @__PURE__ */ _encode(ZodRealError);
var decode = /* @__PURE__ */ _decode(ZodRealError);
var encodeAsync = /* @__PURE__ */ _encodeAsync(ZodRealError);
var decodeAsync = /* @__PURE__ */ _decodeAsync(ZodRealError);
var safeEncode = /* @__PURE__ */ _safeEncode(ZodRealError);
var safeDecode = /* @__PURE__ */ _safeDecode(ZodRealError);
var safeEncodeAsync = /* @__PURE__ */ _safeEncodeAsync(ZodRealError);
var safeDecodeAsync = /* @__PURE__ */ _safeDecodeAsync(ZodRealError);
//#endregion
//#region node_modules/zod/v4/classic/schemas.js
function _ensureDefaultLocale() {
	if (!globalConfig.localeError) config(en_default());
}
function _ensureDefaultMemoizer() {
	if (!globalConfig.memoizer) config({ memoizer: memoizer() });
}
var ZodType = /* @__PURE__ */ $constructor("ZodType", (inst, def) => {
	_ensureDefaultLocale();
	$ZodType.init(inst, def);
	inst.def = def;
	inst.type = def.type;
	return inst;
}, {
	check(...chks) {
		const def = this.def;
		return this.clone(mergeDefs(def, { checks: [...def.checks ?? [], ...chks.map((ch) => typeof ch === "function" ? { _zod: {
			check: ch,
			def: { check: "custom" },
			onattach: []
		} } : ch)] }), { parent: true });
	},
	with(...chks) {
		return this.check(...chks);
	},
	clone(def, params) {
		return clone(this, def, params);
	},
	brand() {
		return this;
	},
	register(reg, meta) {
		reg.add(this, meta);
		return this;
	},
	refine(check, params) {
		return this.check(refine(check, params));
	},
	superRefine(refinement, params) {
		return this.check(superRefine(refinement, params));
	},
	overwrite(fn) {
		return this.check(/* @__PURE__ */ _overwrite(fn));
	},
	optional() {
		return optional(this);
	},
	exactOptional() {
		return exactOptional(this);
	},
	nullable() {
		return nullable(this);
	},
	nullish() {
		return optional(nullable(this));
	},
	nonoptional(params) {
		return nonoptional(this, params);
	},
	array() {
		return array(this);
	},
	or(arg) {
		return union([this, arg]);
	},
	and(arg) {
		return intersection(this, arg);
	},
	transform(tx) {
		return pipe(this, transform(tx));
	},
	default(d) {
		return _default(this, d);
	},
	prefault(d) {
		return prefault(this, d);
	},
	catch(params) {
		return _catch(this, params);
	},
	pipe(target) {
		return pipe(this, target);
	},
	readonly() {
		return readonly(this);
	},
	describe(description) {
		const cl = this.clone();
		globalRegistry.add(cl, { description });
		return cl;
	},
	meta(...args) {
		if (args.length === 0) return globalRegistry.get(this);
		const cl = this.clone();
		globalRegistry.add(cl, args[0]);
		return cl;
	},
	isOptional() {
		return this.safeParse(void 0).success;
	},
	isNullable() {
		return this.safeParse(null).success;
	},
	apply(fn, ...args) {
		return args.length === 0 ? fn(this) : fn(this, ...args);
	},
	get "~standard"() {
		return hide(this, "~standard", {
			...standardProps(this),
			jsonSchema: {
				input: createStandardJSONSchemaMethod(this, "input"),
				output: createStandardJSONSchemaMethod(this, "output")
			}
		});
	},
	set "~standard"(value) {
		own(this, "~standard", value);
	},
	parse: function _parse(data, params) {
		return parse(this, data, params, { callee: _parse });
	},
	parseAsync: async function _parseAsync(data, params) {
		return await parseAsync(this, data, params, { callee: _parseAsync });
	},
	safeParse(data, params) {
		return safeParse(this, data, params);
	},
	async safeParseAsync(data, params) {
		return safeParseAsync(this, data, params);
	},
	get spa() {
		return this?.safeParseAsync;
	},
	set spa(value) {
		own(this, "spa", value);
	},
	validate(data, params) {
		return validate(this, data, params);
	},
	validateAsync(data, params) {
		return validateAsync$1(this, data, params);
	},
	encode: function _encode(data, params) {
		return encode(this, data, params, { callee: _encode });
	},
	decode: function _decode(data, params) {
		return decode(this, data, params, { callee: _decode });
	},
	encodeAsync: async function _encodeAsync(data, params) {
		return await encodeAsync(this, data, params, { callee: _encodeAsync });
	},
	decodeAsync: async function _decodeAsync(data, params) {
		return await decodeAsync(this, data, params, { callee: _decodeAsync });
	},
	safeEncode(data, params) {
		return safeEncode(this, data, params);
	},
	safeDecode(data, params) {
		return safeDecode(this, data, params);
	},
	async safeEncodeAsync(data, params) {
		return safeEncodeAsync(this, data, params);
	},
	async safeDecodeAsync(data, params) {
		return safeDecodeAsync(this, data, params);
	},
	toJSONSchema(params) {
		return createToJSONSchemaMethod(this, {})(params);
	},
	get description() {
		return globalRegistry.get(this)?.description;
	},
	get _def() {
		return this._zod.def;
	}
});
/** @internal */
var _ZodString = /* @__PURE__ */ $constructor("_ZodString", (inst, def) => {
	$ZodString.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => stringProcessor(inst, ctx, json, params);
}, /* @__PURE__ */ derived({
	format: (inst) => aggregateChecks(inst).format ?? null,
	minLength: (inst) => aggregateChecks(inst).minimum ?? null,
	maxLength: (inst) => aggregateChecks(inst).maximum ?? null
}, {
	regex(...args) {
		return this.check(/* @__PURE__ */ _regex(...args));
	},
	includes(...args) {
		return this.check(/* @__PURE__ */ _includes(...args));
	},
	startsWith(...args) {
		return this.check(/* @__PURE__ */ _startsWith(...args));
	},
	endsWith(...args) {
		return this.check(/* @__PURE__ */ _endsWith(...args));
	},
	min(...args) {
		return this.check(/* @__PURE__ */ _minLength(...args));
	},
	max(...args) {
		return this.check(/* @__PURE__ */ _maxLength(...args));
	},
	length(...args) {
		return this.check(/* @__PURE__ */ _length(...args));
	},
	nonempty(...args) {
		return this.check(/* @__PURE__ */ _minLength(1, ...args));
	},
	lowercase(params) {
		return this.check(/* @__PURE__ */ _lowercase(params));
	},
	uppercase(params) {
		return this.check(/* @__PURE__ */ _uppercase(params));
	},
	trim() {
		return this.check(/* @__PURE__ */ _trim());
	},
	normalize(...args) {
		return this.check(/* @__PURE__ */ _normalize(...args));
	},
	toLowerCase() {
		return this.check(/* @__PURE__ */ _toLowerCase());
	},
	toUpperCase() {
		return this.check(/* @__PURE__ */ _toUpperCase());
	},
	slugify() {
		return this.check(/* @__PURE__ */ _slugify());
	}
}));
var ZodString = /* @__PURE__ */ $constructor("ZodString", (inst, def) => {
	$ZodString.init(inst, def);
	_ZodString.init(inst, def);
}, {
	email(params) {
		return this.check(/* @__PURE__ */ _email(ZodEmail, params));
	},
	url(params) {
		return this.check(/* @__PURE__ */ _url(ZodURL, params));
	},
	jwt(params) {
		return this.check(/* @__PURE__ */ _jwt(ZodJWT, params));
	},
	emoji(params) {
		return this.check(/* @__PURE__ */ _emoji(ZodEmoji, params));
	},
	guid(params) {
		return this.check(/* @__PURE__ */ _guid(ZodGUID, params));
	},
	uuid(params) {
		return this.check(/* @__PURE__ */ _uuid(ZodUUID, params));
	},
	uuidv4(params) {
		return this.check(/* @__PURE__ */ _uuidv4(ZodUUID, params));
	},
	uuidv6(params) {
		return this.check(/* @__PURE__ */ _uuidv6(ZodUUID, params));
	},
	uuidv7(params) {
		return this.check(/* @__PURE__ */ _uuidv7(ZodUUID, params));
	},
	nanoid(params) {
		return this.check(/* @__PURE__ */ _nanoid(ZodNanoID, params));
	},
	cuid(params) {
		return this.check(/* @__PURE__ */ _cuid(ZodCUID, params));
	},
	cuid2(params) {
		return this.check(/* @__PURE__ */ _cuid2(ZodCUID2, params));
	},
	ulid(params) {
		return this.check(/* @__PURE__ */ _ulid(ZodULID, params));
	},
	base64(params) {
		return this.check(/* @__PURE__ */ _base64(ZodBase64, params));
	},
	base64url(params) {
		return this.check(/* @__PURE__ */ _base64url(ZodBase64URL, params));
	},
	xid(params) {
		return this.check(/* @__PURE__ */ _xid(ZodXID, params));
	},
	ksuid(params) {
		return this.check(/* @__PURE__ */ _ksuid(ZodKSUID, params));
	},
	ipv4(params) {
		return this.check(/* @__PURE__ */ _ipv4(ZodIPv4, params));
	},
	ipv6(params) {
		return this.check(/* @__PURE__ */ _ipv6(ZodIPv6, params));
	},
	cidrv4(params) {
		return this.check(/* @__PURE__ */ _cidrv4(ZodCIDRv4, params));
	},
	cidrv6(params) {
		return this.check(/* @__PURE__ */ _cidrv6(ZodCIDRv6, params));
	},
	e164(params) {
		return this.check(/* @__PURE__ */ _e164(ZodE164, params));
	},
	datetime(params) {
		return this.check(/* @__PURE__ */ _isoDateTime(ZodISODateTime, params));
	},
	date(params) {
		return this.check(/* @__PURE__ */ _isoDate(ZodISODate, params));
	},
	time(params) {
		return this.check(/* @__PURE__ */ _isoTime(ZodISOTime, params));
	},
	duration(params) {
		return this.check(/* @__PURE__ */ _isoDuration(ZodISODuration, params));
	}
});
function string(params) {
	return /* @__PURE__ */ _string(ZodString, params);
}
var ZodStringFormat = /* @__PURE__ */ $constructor("ZodStringFormat", (inst, def) => {
	$ZodStringFormat.init(inst, def);
	_ZodString.init(inst, def);
});
var ZodISODateTime = /* @__PURE__ */ $constructor("ZodISODateTime", (inst, def) => {
	$ZodISODateTime.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodISODate = /* @__PURE__ */ $constructor("ZodISODate", (inst, def) => {
	$ZodISODate.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodISOTime = /* @__PURE__ */ $constructor("ZodISOTime", (inst, def) => {
	$ZodISOTime.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodISODuration = /* @__PURE__ */ $constructor("ZodISODuration", (inst, def) => {
	$ZodISODuration.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodEmail = /* @__PURE__ */ $constructor("ZodEmail", (inst, def) => {
	$ZodEmail.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodGUID = /* @__PURE__ */ $constructor("ZodGUID", (inst, def) => {
	$ZodGUID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodUUID = /* @__PURE__ */ $constructor("ZodUUID", (inst, def) => {
	$ZodUUID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodURL = /* @__PURE__ */ $constructor("ZodURL", (inst, def) => {
	$ZodURL.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodEmoji = /* @__PURE__ */ $constructor("ZodEmoji", (inst, def) => {
	$ZodEmoji.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodNanoID = /* @__PURE__ */ $constructor("ZodNanoID", (inst, def) => {
	$ZodNanoID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
/**
* @deprecated CUID v1 is deprecated by its authors due to information leakage
* (timestamps embedded in the id). Use {@link ZodCUID2} instead.
* See https://github.com/paralleldrive/cuid.
*/
var ZodCUID = /* @__PURE__ */ $constructor("ZodCUID", (inst, def) => {
	$ZodCUID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodCUID2 = /* @__PURE__ */ $constructor("ZodCUID2", (inst, def) => {
	$ZodCUID2.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodULID = /* @__PURE__ */ $constructor("ZodULID", (inst, def) => {
	$ZodULID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodXID = /* @__PURE__ */ $constructor("ZodXID", (inst, def) => {
	$ZodXID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodKSUID = /* @__PURE__ */ $constructor("ZodKSUID", (inst, def) => {
	$ZodKSUID.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodIPv4 = /* @__PURE__ */ $constructor("ZodIPv4", (inst, def) => {
	$ZodIPv4.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodIPv6 = /* @__PURE__ */ $constructor("ZodIPv6", (inst, def) => {
	$ZodIPv6.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodCIDRv4 = /* @__PURE__ */ $constructor("ZodCIDRv4", (inst, def) => {
	$ZodCIDRv4.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodCIDRv6 = /* @__PURE__ */ $constructor("ZodCIDRv6", (inst, def) => {
	$ZodCIDRv6.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodBase64 = /* @__PURE__ */ $constructor("ZodBase64", (inst, def) => {
	$ZodBase64.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodBase64URL = /* @__PURE__ */ $constructor("ZodBase64URL", (inst, def) => {
	$ZodBase64URL.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodE164 = /* @__PURE__ */ $constructor("ZodE164", (inst, def) => {
	$ZodE164.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodJWT = /* @__PURE__ */ $constructor("ZodJWT", (inst, def) => {
	$ZodJWT.init(inst, def);
	ZodStringFormat.init(inst, def);
});
var ZodNumber = /* @__PURE__ */ $constructor("ZodNumber", (inst, def) => {
	$ZodNumber.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => numberProcessor(inst, ctx, json, params);
	inst.isFinite = true;
}, /* @__PURE__ */ derived({
	minValue: (inst) => {
		const { minimum, exclusiveMinimum } = aggregateChecks(inst);
		return Math.max(minimum ?? Number.NEGATIVE_INFINITY, exclusiveMinimum ?? Number.NEGATIVE_INFINITY);
	},
	maxValue: (inst) => {
		const { maximum, exclusiveMaximum } = aggregateChecks(inst);
		return Math.min(maximum ?? Number.POSITIVE_INFINITY, exclusiveMaximum ?? Number.POSITIVE_INFINITY);
	},
	isInt: (inst) => {
		const { isInt, multipleOf } = aggregateChecks(inst);
		return !!isInt || !!multipleOf?.some(Number.isSafeInteger);
	},
	format: (inst) => aggregateChecks(inst).format ?? null
}, {
	gt(value, params) {
		return this.check(/* @__PURE__ */ _gt(value, params));
	},
	gte(value, params) {
		return this.check(/* @__PURE__ */ _gte(value, params));
	},
	min(value, params) {
		return this.check(/* @__PURE__ */ _gte(value, params));
	},
	lt(value, params) {
		return this.check(/* @__PURE__ */ _lt(value, params));
	},
	lte(value, params) {
		return this.check(/* @__PURE__ */ _lte(value, params));
	},
	max(value, params) {
		return this.check(/* @__PURE__ */ _lte(value, params));
	},
	int(params) {
		return this.check(int(params));
	},
	safe(params) {
		return this.check(int(params));
	},
	positive(params) {
		return this.check(/* @__PURE__ */ _gt(0, params));
	},
	nonnegative(params) {
		return this.check(/* @__PURE__ */ _gte(0, params));
	},
	negative(params) {
		return this.check(/* @__PURE__ */ _lt(0, params));
	},
	nonpositive(params) {
		return this.check(/* @__PURE__ */ _lte(0, params));
	},
	multipleOf(value, params) {
		return this.check(/* @__PURE__ */ _multipleOf(value, params));
	},
	step(value, params) {
		return this.check(/* @__PURE__ */ _multipleOf(value, params));
	},
	finite() {
		return this;
	}
}));
function number(params) {
	return /* @__PURE__ */ _number(ZodNumber, params);
}
var ZodNumberFormat = /* @__PURE__ */ $constructor("ZodNumberFormat", (inst, def) => {
	$ZodNumberFormat.init(inst, def);
	ZodNumber.init(inst, def);
});
function int(params) {
	return /* @__PURE__ */ _int(ZodNumberFormat, params);
}
var ZodBoolean = /* @__PURE__ */ $constructor("ZodBoolean", (inst, def) => {
	$ZodBoolean.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => booleanProcessor(inst, ctx, json, params);
});
function boolean(params) {
	return /* @__PURE__ */ _boolean(ZodBoolean, params);
}
var ZodUnknown = /* @__PURE__ */ $constructor("ZodUnknown", (inst, def) => {
	$ZodUnknown.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => void 0;
});
function unknown() {
	return /* @__PURE__ */ _unknown(ZodUnknown);
}
var ZodNever = /* @__PURE__ */ $constructor("ZodNever", (inst, def) => {
	$ZodNever.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => neverProcessor(inst, ctx, json, params);
});
function never(params) {
	return /* @__PURE__ */ _never(ZodNever, params);
}
var ZodArray = /* @__PURE__ */ $constructor("ZodArray", (inst, def) => {
	_ensureDefaultMemoizer();
	$ZodArray.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => arrayProcessor(inst, ctx, json, params);
	inst.element = def.element;
}, {
	min(n, params) {
		return this.check(/* @__PURE__ */ _minLength(n, params));
	},
	nonempty(params) {
		return this.check(/* @__PURE__ */ _minLength(1, params));
	},
	max(n, params) {
		return this.check(/* @__PURE__ */ _maxLength(n, params));
	},
	length(n, params) {
		return this.check(/* @__PURE__ */ _length(n, params));
	},
	unwrap() {
		return this.element;
	}
});
function array(element, params) {
	return /* @__PURE__ */ _array(ZodArray, element, params);
}
var ZodObject = /* @__PURE__ */ $constructor("ZodObject", (inst, def) => {
	_ensureDefaultMemoizer();
	$ZodObjectJIT.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => objectProcessor(inst, ctx, json, params);
	installLazyProp(inst, "shape", (self) => self._zod.def.shape, false);
}, {
	keyof() {
		return _enum(Object.keys(this._zod.def.shape));
	},
	catchall(catchall) {
		return this.clone(mergeDefs(this._zod.def, { catchall }));
	},
	passthrough() {
		return this.clone(mergeDefs(this._zod.def, { catchall: unknown() }));
	},
	loose() {
		return this.clone(mergeDefs(this._zod.def, { catchall: unknown() }));
	},
	strict() {
		return this.clone(mergeDefs(this._zod.def, { catchall: never() }));
	},
	strip() {
		return this.clone(mergeDefs(this._zod.def, { catchall: void 0 }));
	},
	extend(incoming) {
		return extend(this, incoming);
	},
	safeExtend(incoming) {
		return safeExtend(this, incoming);
	},
	merge(other) {
		return merge(this, other);
	},
	pick(mask) {
		return pick(this, mask);
	},
	omit(mask) {
		return omit(this, mask);
	},
	partial(...args) {
		return partial(ZodOptional, this, args[0]);
	},
	exactPartial(...args) {
		return partial(ZodExactOptional, this, args[0], "exactPartial");
	},
	required(...args) {
		return required(ZodNonOptional, this, args[0]);
	}
});
function object(shape, params) {
	return new ZodObject({
		type: "object",
		shape: shape ?? {},
		...normalizeParams(params)
	});
}
var ZodUnion = /* @__PURE__ */ $constructor("ZodUnion", (inst, def) => {
	$ZodUnion.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => unionProcessor(inst, ctx, json, params);
	inst.options = def.options;
});
function union(options, params) {
	return new ZodUnion({
		type: "union",
		options,
		...normalizeParams(params)
	});
}
var ZodIntersection = /* @__PURE__ */ $constructor("ZodIntersection", (inst, def) => {
	$ZodIntersection.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => intersectionProcessor(inst, ctx, json, params);
});
function intersection(left, right) {
	return new ZodIntersection({
		type: "intersection",
		left,
		right
	});
}
var ZodTuple = /* @__PURE__ */ $constructor("ZodTuple", (inst, def) => {
	_ensureDefaultMemoizer();
	$ZodTuple.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => tupleProcessor(inst, ctx, json, params);
}, {
	rest(rest) {
		return this.clone({
			...this._zod.def,
			rest
		});
	},
	partial() {
		const def = this._zod.def;
		if (def.checks?.length) throw new Error(".partial() cannot be used on tuple schemas containing refinements");
		return this.clone({
			...def,
			items: def.items.map((item) => new ZodOptional({
				type: "optional",
				innerType: item
			}))
		});
	}
});
function tuple(items, _paramsOrRest, _params) {
	const hasRest = _paramsOrRest instanceof $ZodType;
	return new ZodTuple({
		type: "tuple",
		items,
		rest: hasRest ? _paramsOrRest : null,
		...normalizeParams(hasRest ? _params : _paramsOrRest)
	});
}
var ZodRecord = /* @__PURE__ */ $constructor("ZodRecord", (inst, def) => {
	_ensureDefaultMemoizer();
	$ZodRecord.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => recordProcessor(inst, ctx, json, params);
	inst.keyType = def.keyType;
	inst.valueType = def.valueType;
});
function record(keyType, valueType, params) {
	if (!valueType || !valueType._zod) return new ZodRecord({
		type: "record",
		keyType: string(),
		valueType: keyType,
		...normalizeParams(valueType)
	});
	return new ZodRecord({
		type: "record",
		keyType,
		valueType,
		...normalizeParams(params)
	});
}
var ZodEnum = /* @__PURE__ */ $constructor("ZodEnum", (inst, def) => {
	$ZodEnum.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => enumProcessor(inst, ctx, json, params);
	inst.enum = def.entries;
	inst.options = [...inst._zod.values];
	const keys = new Set(Object.keys(def.entries));
	inst.extract = (values, params) => {
		const newEntries = {};
		for (const value of values) if (keys.has(value)) newEntries[value] = def.entries[value];
		else throw new Error(`Key ${value} not found in enum`);
		return new ZodEnum({
			...def,
			checks: [],
			...normalizeParams(params),
			entries: newEntries
		});
	};
	inst.exclude = (values, params) => {
		const newEntries = { ...def.entries };
		for (const value of values) if (keys.has(value)) delete newEntries[value];
		else throw new Error(`Key ${value} not found in enum`);
		return new ZodEnum({
			...def,
			checks: [],
			...normalizeParams(params),
			entries: newEntries
		});
	};
});
function _enum(values, params) {
	return new ZodEnum({
		type: "enum",
		entries: Array.isArray(values) ? Object.fromEntries(values.map((v) => [v, v])) : values,
		...normalizeParams(params)
	});
}
var ZodLiteral = /* @__PURE__ */ $constructor("ZodLiteral", (inst, def) => {
	$ZodLiteral.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => literalProcessor(inst, ctx, json, params);
	inst.values = new Set(def.values);
	Object.defineProperty(inst, "value", { get() {
		if (def.values.length > 1) throw new Error("This schema contains multiple valid literal values. Use `.values` instead.");
		return def.values[0];
	} });
});
function literal(value, params) {
	return new ZodLiteral({
		type: "literal",
		values: Array.isArray(value) ? value : [value],
		...normalizeParams(params)
	});
}
var ZodTransform = /* @__PURE__ */ $constructor("ZodTransform", (inst, def) => {
	_ensureDefaultMemoizer();
	$ZodTransform.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => transformProcessor(inst, ctx, json, params);
	inst._zod.parse = (payload, _ctx) => {
		if (_ctx.direction === "backward") throw new $ZodEncodeError(inst.constructor.name);
		payload.addIssue = (issue$1) => {
			if (typeof issue$1 === "string") payload.issues.push(issue(issue$1, payload.value, def));
			else {
				const _issue = issue$1;
				if (_issue.fatal) _issue.continue = false;
				_issue.code ?? (_issue.code = "custom");
				if (!("input" in _issue)) _issue.input = payload.value;
				_issue.inst ?? (_issue.inst = inst);
				payload.issues.push(issue(_issue));
			}
		};
		const output = def.transform(payload.value, payload);
		if (output instanceof Promise) return output.then((output) => {
			payload.value = output;
			return payload;
		});
		payload.value = output;
		return payload;
	};
});
function transform(fn) {
	return new ZodTransform({
		type: "transform",
		transform: fn
	});
}
var ZodOptional = /* @__PURE__ */ $constructor("ZodOptional", (inst, def) => {
	$ZodOptional.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => optionalProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function optional(innerType) {
	return new ZodOptional({
		type: "optional",
		innerType
	});
}
var ZodExactOptional = /* @__PURE__ */ $constructor("ZodExactOptional", (inst, def) => {
	$ZodExactOptional.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => optionalProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function exactOptional(innerType) {
	return new ZodExactOptional({
		type: "optional",
		innerType
	});
}
var ZodNullable = /* @__PURE__ */ $constructor("ZodNullable", (inst, def) => {
	$ZodNullable.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => nullableProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function nullable(innerType) {
	return new ZodNullable({
		type: "nullable",
		innerType
	});
}
var ZodDefault = /* @__PURE__ */ $constructor("ZodDefault", (inst, def) => {
	$ZodDefault.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => defaultProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
	inst.removeDefault = inst.unwrap;
});
function _default(innerType, defaultValue) {
	return new ZodDefault({
		type: "default",
		innerType,
		get defaultValue() {
			return typeof defaultValue === "function" ? defaultValue() : shallowClone(defaultValue);
		}
	});
}
var ZodPrefault = /* @__PURE__ */ $constructor("ZodPrefault", (inst, def) => {
	$ZodPrefault.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => prefaultProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function prefault(innerType, defaultValue) {
	return new ZodPrefault({
		type: "prefault",
		innerType,
		get defaultValue() {
			return typeof defaultValue === "function" ? defaultValue() : shallowClone(defaultValue);
		}
	});
}
var ZodNonOptional = /* @__PURE__ */ $constructor("ZodNonOptional", (inst, def) => {
	$ZodNonOptional.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => nonoptionalProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function nonoptional(innerType, params) {
	return new ZodNonOptional({
		type: "nonoptional",
		innerType,
		...normalizeParams(params)
	});
}
var ZodCatch = /* @__PURE__ */ $constructor("ZodCatch", (inst, def) => {
	$ZodCatch.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => catchProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
	inst.removeCatch = inst.unwrap;
});
function _catch(innerType, catchValue) {
	return new ZodCatch({
		type: "catch",
		innerType,
		catchValue: typeof catchValue === "function" ? catchValue : constantCatch(catchValue)
	});
}
var ZodPipe = /* @__PURE__ */ $constructor("ZodPipe", (inst, def) => {
	$ZodPipe.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => pipeProcessor(inst, ctx, json, params);
	inst.in = def.in;
	inst.out = def.out;
});
function pipe(in_, out) {
	return new ZodPipe({
		type: "pipe",
		in: in_,
		out
	});
}
var ZodReadonly = /* @__PURE__ */ $constructor("ZodReadonly", (inst, def) => {
	$ZodReadonly.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => readonlyProcessor(inst, ctx, json, params);
	inst.unwrap = () => inst._zod.def.innerType;
});
function readonly(innerType) {
	return new ZodReadonly({
		type: "readonly",
		innerType
	});
}
var ZodCustom = /* @__PURE__ */ $constructor("ZodCustom", (inst, def) => {
	$ZodCustom.init(inst, def);
	ZodType.init(inst, def);
	inst._zod.processJSONSchema = (ctx, json, params) => customProcessor(inst, ctx, json, params);
});
function refine(fn, _params = {}) {
	return /* @__PURE__ */ _refine(ZodCustom, fn, _params);
}
function superRefine(fn, params) {
	return /* @__PURE__ */ _superRefine(fn, params);
}
//#endregion
//#region lib/domain.ts
var DomainError = class extends Error {};
var id = string().uuid();
var title = string().trim().min(1).max(160);
var text = string().max(12e3);
var provenance = _enum([
	"original",
	"imported",
	"simulated",
	"recorded",
	"generated"
]);
var reviewStatus = _enum([
	"unreviewed",
	"investigate",
	"uncertain",
	"dismissed"
]);
var rasterTileSchema = object({
	mediaId: id,
	window: tuple([
		number().int().nonnegative(),
		number().int().nonnegative(),
		number().int().positive(),
		number().int().positive()
	]),
	width: number().int().positive().max(2048),
	height: number().int().positive().max(2048)
});
var rasterSourceSchema = object({
	fileName: title,
	relativePath: string().max(2e3),
	bytes: number().int().positive().max(Number.MAX_SAFE_INTEGER),
	lastModified: number().int().nonnegative(),
	fingerprint: string().regex(/^[a-f0-9]{64}$/),
	fingerprintMethod: literal("sampled-sha256"),
	width: number().int().positive().max(1e6),
	height: number().int().positive().max(1e6),
	bands: number().int().positive().max(64),
	bits: array(number().int().positive().max(64)).max(64),
	geoKeys: record(string(), union([number(), string()])).default({}),
	pixelScale: array(number()).max(16).default([]),
	tiePoints: array(number()).max(256).default([]),
	transformation: array(number()).max(16).default([]),
	sidecars: array(object({
		name: string().max(2e3),
		text: string().max(16384)
	})).max(8).default([]),
	display: object({
		method: _enum([
			"rgb-byte",
			"linear-range",
			"photometric-rgb"
		]),
		ranges: array(tuple([number(), number()])).max(4),
		previewLevel: number().int().nonnegative(),
		tileEdge: literal(1536),
		jpegQuality: literal(.9)
	}),
	tiles: array(rasterTileSchema).min(1).max(1024)
});
var mediaSchema = object({
	id,
	name: title,
	mimeType: string().max(120),
	bytes: number().int().positive().max(64 * 1024 * 1024),
	sha256: string().regex(/^[a-f0-9]{64}$/)
});
var affineSchema = tuple([
	number().finite(),
	number().finite(),
	number().finite(),
	number().finite(),
	number().finite(),
	number().finite()
]).refine(([a, b, , d, e]) => Math.abs(a * e - b * d) > 1e-12, "Affine transform must be non-degenerate.");
var imageGeoSchema = object({
	crs: _enum(["EPSG:4326", "EPSG:27700"]),
	source: _enum(["geotiff", "worldfile"]),
	pixelToGrid: affineSchema,
	fitResidualM: number().finite().min(0).max(.05)
});
var imageOffsetSchema = object({
	east: number().finite().min(-500).max(500),
	north: number().finite().min(-500).max(500)
});
var alignmentMethodSchema = _enum(["confirmed", "coordinates"]);
var imageSchema = object({
	id,
	title,
	date: string().max(32),
	sourceNote: text,
	origin: provenance,
	mediaId: id.nullable(),
	samplePath: string().max(120).nullable(),
	width: number().int().positive().max(12e3),
	height: number().int().positive().max(12e3),
	alignmentGroup: string().max(80).nullable(),
	alignmentMethod: alignmentMethodSchema.optional(),
	geo: imageGeoSchema.optional(),
	offsetM: imageOffsetSchema.optional(),
	raster: rasterSourceSchema.optional(),
	importKey: string().regex(/^[a-f0-9]{64}$/).optional()
});
var reviewSchema = object({
	id,
	recordedAt: number().int().nonnegative(),
	status: reviewStatus,
	note: string().max(3e3),
	imageIds: array(id).min(1).max(6)
});
var observationBoundsSchema = tuple([
	number().min(0).max(1),
	number().min(0).max(1),
	number().min(0).max(1),
	number().min(0).max(1)
]).refine(([left, top, right, bottom]) => right > left && bottom > top, "Bounds must define a non-empty area [left, top, right, bottom].");
var observationSchema = object({
	id,
	title,
	description: string().max(3e3),
	origin: provenance,
	location: object({
		x: number().min(0).max(1),
		y: number().min(0).max(1)
	}),
	bounds: observationBoundsSchema.optional(),
	imageIds: array(id).min(1).max(6),
	alternative: string().max(3e3),
	reviews: array(reviewSchema).max(1e3).default([])
});
var artworkVersionSchema = object({
	id,
	createdAt: number().int().nonnegative(),
	mediaId: id,
	origin: _enum(["imported", "generated"]),
	prompt: text,
	referenceImageId: id.nullable(),
	parentVersionId: id.nullable(),
	model: string().max(160).nullable(),
	description: text
});
var artworkSchema = object({
	id,
	title,
	idea: text,
	description: text,
	versions: array(artworkVersionSchema).max(100)
});
var transcriptSchema = object({
	id,
	createdAt: number().int().nonnegative(),
	text,
	origin: _enum([
		"imported",
		"transcribed",
		"edited",
		"synthetic"
	]),
	parentId: id.nullable(),
	model: string().max(160).nullable(),
	segments: array(object({
		startMs: number().int().nonnegative(),
		endMs: number().int().nonnegative(),
		text
	})).max(1e3)
});
var quotationSchema = object({
	responseId: id,
	transcriptId: id,
	start: number().int().nonnegative(),
	end: number().int().positive(),
	text
});
var themeSchema = object({
	id,
	title,
	interpretation: text,
	lifeConnection: text,
	origin: _enum(["human", "ai"]),
	review: _enum([
		"suggested",
		"accepted",
		"rejected"
	]).optional(),
	quotations: array(quotationSchema).min(1).max(1e3),
	createdAt: number().int().nonnegative()
});
var responseSchema = object({
	id,
	name: title,
	origin: _enum(["imported", "synthetic"]),
	mediaId: id.nullable(),
	synthetic: literal(true).optional(),
	durationMs: number().int().nonnegative().max(3e5).nullable(),
	transcripts: array(transcriptSchema).max(100),
	createdAt: number().int().nonnegative()
});
var analysisSchema = object({
	id,
	question: text,
	summary: text,
	observations: array(string().max(3e3)).max(20),
	limitations: array(string().max(3e3)).max(20),
	imageIds: array(id).max(6),
	observationId: id.nullable(),
	model: string().max(160).nullable(),
	origin: _enum([
		"live",
		"recorded",
		"human"
	]),
	createdAt: number().int().nonnegative()
});
var projectSchema = object({
	format: literal("parallel-worlds-plugin"),
	version: literal(1),
	id,
	name: title,
	starter: literal("whitehawk").optional(),
	revision: number().int().nonnegative(),
	createdAt: number().int().nonnegative(),
	updatedAt: number().int().nonnegative(),
	images: array(imageSchema).max(100),
	observations: array(observationSchema).max(1e3),
	artworks: array(artworkSchema).max(1e3),
	responses: array(responseSchema).max(1e3),
	themes: array(themeSchema).max(1e3),
	analyses: array(analysisSchema).max(1e3),
	media: array(mediaSchema).max(5e3),
	removedAnalyses: array(analysisSchema).max(1e3).optional(),
	importedFrom: object({
		projectId: id,
		name: title,
		createdAt: number().int().nonnegative(),
		importedAt: number().int().nonnegative()
	}).optional()
});
function imageMediaIds(image) {
	return [...image.mediaId ? [image.mediaId] : [], ...image.raster?.tiles.map((tile) => tile.mediaId) ?? []];
}
function rasterTilePosition(source, index, x, y) {
	const tile = source.tiles[index];
	if (!tile) throw new DomainError("This detail tile is unavailable.");
	const [left, top, right, bottom] = tile.window;
	return {
		x: (left + x * (right - left)) / source.width,
		y: (top + y * (bottom - top)) / source.height
	};
}
function rasterTileBounds(source, index, bounds) {
	const topLeft = rasterTilePosition(source, index, bounds[0], bounds[1]);
	const bottomRight = rasterTilePosition(source, index, bounds[2], bounds[3]);
	return [
		topLeft.x,
		topLeft.y,
		bottomRight.x,
		bottomRight.y
	];
}
function applyAffine(m, x, y) {
	return [m[0] * x + m[1] * y + m[2], m[3] * x + m[4] * y + m[5]];
}
function sourcePixelSize(image) {
	return {
		width: image.raster?.width ?? image.width,
		height: image.raster?.height ?? image.height
	};
}
function gridFootprint(width, height, pixelToGrid, offset) {
	const m = [
		pixelToGrid[0],
		pixelToGrid[1],
		pixelToGrid[2] + (offset?.east ?? 0),
		pixelToGrid[3],
		pixelToGrid[4],
		pixelToGrid[5] + (offset?.north ?? 0)
	];
	const corners = [
		applyAffine(m, 0, 0),
		applyAffine(m, width, 0),
		applyAffine(m, width, height),
		applyAffine(m, 0, height)
	];
	const easts = corners.map((p) => p[0]);
	const norths = corners.map((p) => p[1]);
	const minEast = Math.min(...easts), maxEast = Math.max(...easts);
	const minNorth = Math.min(...norths), maxNorth = Math.max(...norths);
	const widthM = maxEast - minEast, heightM = maxNorth - minNorth;
	return {
		minEast,
		minNorth,
		maxEast,
		maxNorth,
		widthM,
		heightM,
		areaM2: widthM * heightM
	};
}
function footprintOverlapFraction(a, b) {
	const iw = Math.max(0, Math.min(a.maxEast, b.maxEast) - Math.max(a.minEast, b.minEast));
	const ih = Math.max(0, Math.min(a.maxNorth, b.maxNorth) - Math.max(a.minNorth, b.minNorth));
	const smaller = Math.min(a.areaM2, b.areaM2);
	return smaller > 0 ? iw * ih / smaller : 0;
}
function resolveQuotation(project, input) {
	const { responseId, transcriptId, text, start, end, occurrence } = input;
	if (start !== void 0 && end !== void 0) return {
		responseId,
		transcriptId,
		text,
		start,
		end
	};
	const transcript = project.responses.find((item) => item.id === responseId)?.transcripts.find((item) => item.id === transcriptId);
	if (!transcript) throw new DomainError("Read the saved response and choose one of its transcript versions.");
	if (!text.length) throw new DomainError("Supply the exact verbatim wording of the quotation.");
	let first = -1;
	let count = 0;
	for (let index = transcript.text.indexOf(text); index !== -1; index = transcript.text.indexOf(text, index + 1)) {
		count++;
		if (occurrence === count) return {
			responseId,
			transcriptId,
			text,
			start: index,
			end: index + text.length
		};
		if (count === 1) first = index;
		if (count === 2 && occurrence === void 0) throw new DomainError("This passage appears more than once. Supply a longer passage or its occurrence, counting from 1.");
	}
	if (!count) throw new DomainError("This quotation does not match its source. Copy the exact verbatim wording from the saved transcript.");
	if (occurrence !== void 0) throw new DomainError(`This passage occurs ${count} time(s). Choose an occurrence between 1 and ${count}.`);
	return {
		responseId,
		transcriptId,
		text,
		start: first,
		end: first + text.length
	};
}
var looseCharacter = (value) => /[‘’‛′`]/.test(value) ? "'" : /[“”‟″]/.test(value) ? "\"" : /[‐-―−]/.test(value) ? "-" : value.toLowerCase();
/** Lower-cases, unifies quotation marks and dashes and collapses whitespace, keeping each kept character's source offset. */
function looseText(value) {
	let text = "";
	const offsets = [];
	for (let index = 0; index < value.length; index++) {
		if (/\s/.test(value[index])) {
			if (text && !text.endsWith(" ")) {
				text += " ";
				offsets.push(index);
			}
			continue;
		}
		text += looseCharacter(value[index]);
		offsets.push(index);
	}
	return {
		text: text.trimEnd(),
		offsets
	};
}
/**
* Link one response to a theme through its latest text. An exact or loosely matching quote is stored at its source offsets,
* always using the saved wording; when no quote is given or it cannot be found, the whole response is linked instead.
*/
function linkResponseToTheme(project, responseId, quote) {
	const transcript = project.responses.find((item) => item.id === responseId)?.transcripts.at(-1);
	if (!transcript || !transcript.text.trim()) return null;
	const source = transcript.text;
	const wanted = (quote ?? "").trim().replace(/^["'‘“]+|["'’”]+$/g, "").replace(/^(\.\.\.|…)\s*|\s*(\.\.\.|…)$/g, "").trim();
	if (wanted) {
		const exact = source.indexOf(wanted);
		if (exact !== -1) return {
			quotation: {
				responseId,
				transcriptId: transcript.id,
				text: wanted,
				start: exact,
				end: exact + wanted.length
			},
			quoteNotFound: false
		};
		const loose = looseText(source);
		const needle = looseText(wanted).text;
		const found = needle ? loose.text.indexOf(needle) : -1;
		if (found !== -1) {
			const start = loose.offsets[found];
			const end = loose.offsets[found + needle.length - 1] + 1;
			return {
				quotation: {
					responseId,
					transcriptId: transcript.id,
					text: source.slice(start, end),
					start,
					end
				},
				quoteNotFound: false
			};
		}
	}
	const start = source.length - source.trimStart().length;
	const end = source.trimEnd().length;
	return {
		quotation: {
			responseId,
			transcriptId: transcript.id,
			text: source.slice(start, end),
			start,
			end
		},
		quoteNotFound: Boolean(wanted)
	};
}
function writtenResponse(name, text, synthetic) {
	const createdAt = Date.now();
	const origin = synthetic ? "synthetic" : "imported";
	return responseSchema.parse({
		id: crypto.randomUUID(),
		name,
		origin,
		...synthetic ? { synthetic: true } : {},
		mediaId: null,
		durationMs: null,
		createdAt,
		transcripts: [{
			id: crypto.randomUUID(),
			createdAt,
			text,
			origin,
			parentId: null,
			model: null,
			segments: []
		}]
	});
}
function createProject(name) {
	const now = Date.now();
	return projectSchema.parse({
		format: "parallel-worlds-plugin",
		version: 1,
		id: crypto.randomUUID(),
		name,
		revision: 0,
		createdAt: now,
		updatedAt: now,
		images: [],
		observations: [],
		artworks: [],
		responses: [],
		themes: [],
		analyses: [],
		media: []
	});
}
function validateProject(input) {
	const project = projectSchema.parse(input);
	const images = new Set(project.images.map((image) => image.id));
	const observations = new Set(project.observations.map((item) => item.id));
	const allIds = [
		project.id,
		...images,
		...project.media.map((x) => x.id),
		...project.observations.flatMap((x) => [x.id, ...x.reviews.map((r) => r.id)]),
		...project.artworks.flatMap((x) => [x.id, ...x.versions.map((v) => v.id)]),
		...project.responses.flatMap((x) => [x.id, ...x.transcripts.map((t) => t.id)]),
		...project.themes.map((x) => x.id),
		...project.analyses.map((x) => x.id),
		...(project.removedAnalyses ?? []).map((x) => x.id)
	];
	if (new Set(allIds).size !== allIds.length || images.size !== project.images.length) throw new DomainError("The project contains duplicate identifiers.");
	const need = (condition, message) => {
		if (!condition) throw new DomainError(message);
	};
	for (const image of project.images) {
		need(image.mediaId !== null !== (image.samplePath !== null), "An image needs exactly one original source.");
		if (image.mediaId) need(project.media.some((item) => item.id === image.mediaId && item.mimeType.startsWith("image/")), "The original image is missing.");
		if (image.samplePath) need(/^\/samples\/(may|june|august)\.svg$/.test(image.samplePath) && image.origin === "simulated", "Unknown illustrative source.");
		if (image.raster) {
			const source = image.raster;
			need(image.origin === "imported" && Boolean(image.mediaId), "A prepared TIFF needs its saved preview.");
			let area = 0;
			const windows = /* @__PURE__ */ new Set();
			for (const tile of source.tiles) {
				const [left, top, right, bottom] = tile.window;
				need(right > left && bottom > top && right <= source.width && bottom <= source.height, "A detail tile is outside the original raster.");
				need(tile.width === right - left && tile.height === bottom - top, "A detail tile must retain the source pixel resolution.");
				need(left % 1536 === 0 && top % 1536 === 0 && right === Math.min(left + 1536, source.width) && bottom === Math.min(top + 1536, source.height), "Detail tiles must use the recorded complete source grid.");
				const key = `${left},${top}`;
				need(!windows.has(key), "The raster contains a duplicate detail window.");
				windows.add(key);
				area += tile.width * tile.height;
				need(project.media.some((item) => item.id === tile.mediaId && item.mimeType === "image/jpeg"), "A saved detail tile is missing.");
			}
			need(area === source.width * source.height, "The raster detail grid is incomplete.");
		}
	}
	const alignmentGroups = /* @__PURE__ */ new Map();
	for (const image of project.images) if (image.alignmentGroup) {
		const method = image.alignmentMethod ?? "confirmed";
		if (method === "coordinates") need(Boolean(image.geo), "Images aligned by coordinates must include georeferencing.");
		const previous = alignmentGroups.get(image.alignmentGroup);
		if (previous) {
			need(previous.method === method, "An alignment group cannot mix coordinate alignment with manual pixel confirmation.");
			if (method === "confirmed") need(previous.width === image.width && previous.height === image.height, "Aligned images must share prepared pixel dimensions.");
		} else alignmentGroups.set(image.alignmentGroup, {
			method,
			width: image.width,
			height: image.height
		});
	}
	for (const observation of project.observations) {
		need(observation.imageIds.every((value) => images.has(value)), "An observation refers to a missing image.");
		for (const review of observation.reviews) need(review.imageIds.every((value) => images.has(value)), "A review refers to a missing image.");
	}
	for (const artwork of project.artworks) {
		const previous = /* @__PURE__ */ new Set();
		for (const version of artwork.versions) {
			need(project.media.some((item) => item.id === version.mediaId && item.mimeType.startsWith("image/")), "An artwork image is missing.");
			if (version.referenceImageId) need(images.has(version.referenceImageId), "An artwork reference is missing.");
			if (version.parentVersionId) need(previous.has(version.parentVersionId), "An artwork version must refer to an earlier version of this work.");
			previous.add(version.id);
		}
	}
	for (const response of project.responses) {
		if (response.mediaId) need(project.media.some((item) => item.id === response.mediaId && item.mimeType.startsWith("audio/")), "The original recording is missing.");
		const previous = /* @__PURE__ */ new Set();
		for (const transcript of response.transcripts) {
			if (transcript.parentId) need(previous.has(transcript.parentId), "A transcript revision must refer to an earlier transcript.");
			for (const segment of transcript.segments) need(segment.endMs >= segment.startMs && (response.durationMs === null || segment.endMs <= response.durationMs), "A transcript segment is outside the recording.");
			previous.add(transcript.id);
		}
	}
	for (const theme of project.themes) for (const quotation of theme.quotations) {
		const transcript = project.responses.find((value) => value.id === quotation.responseId)?.transcripts.find((value) => value.id === quotation.transcriptId);
		need(Boolean(transcript) && quotation.end > quotation.start && quotation.end <= transcript.text.length && transcript.text.slice(quotation.start, quotation.end) === quotation.text, "A quotation does not match its saved source text.");
	}
	for (const analysis of project.analyses) {
		need(analysis.imageIds.every((value) => images.has(value)), "An analysis refers to a missing image.");
		if (analysis.observationId) need(observations.has(analysis.observationId), "An analysis refers to a missing observation.");
	}
	return project;
}
function correctTranscript(project, responseId, transcriptId, text) {
	const next = structuredClone(project);
	const response = next.responses.find((value) => value.id === responseId);
	const original = response?.transcripts.find((value) => value.id === transcriptId);
	if (!response || !original) throw new DomainError("The source transcript is unavailable.");
	if (response.transcripts.at(-1)?.id !== transcriptId) throw new DomainError("A newer transcript exists. Review it before saving your changes.");
	response.transcripts.push(transcriptSchema.parse({
		id: crypto.randomUUID(),
		createdAt: Date.now(),
		text,
		origin: "edited",
		parentId: transcriptId,
		model: null,
		segments: []
	}));
	return validateProject(next);
}
//#endregion
//#region lib/store.ts
var AppError = class extends Error {
	constructor(message, status = 400) {
		super(message);
		this.status = status;
	}
};
var ProjectStore = class {
	constructor(db, ownerId) {
		this.db = db;
		this.ownerId = ownerId;
		if (!ownerId) throw new AppError("Sign in to open your projects.", 401);
	}
	async list() {
		return (await this.db.prepare("SELECT id, name, revision, created_at AS createdAt, updated_at AS updatedAt FROM projects WHERE owner_id = ? ORDER BY updated_at DESC LIMIT 1000").bind(this.ownerId).all()).results;
	}
	async get(projectId) {
		const row = await this.db.prepare("SELECT data FROM projects WHERE id = ? AND owner_id = ?").bind(projectId, this.ownerId).first();
		if (!row) throw new AppError("This project is unavailable to your account.", 404);
		return validateProject(JSON.parse(row.data));
	}
	async create(input) {
		const project = validateProject(input);
		await this.db.prepare("INSERT INTO projects (id, owner_id, name, revision, data, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)").bind(project.id, this.ownerId, project.name, project.revision, JSON.stringify(project), project.createdAt, project.updatedAt).run();
		return project;
	}
	async delete(projectId, confirmName, expectedRevision) {
		let condition = "";
		const values = [projectId, this.ownerId];
		if (confirmName !== void 0) {
			condition += " AND name = ?";
			values.push(confirmName);
		}
		if (expectedRevision !== void 0) {
			condition += " AND revision = ?";
			values.push(expectedRevision);
		}
		const [deleted] = await this.db.batch([this.db.prepare(`DELETE FROM projects WHERE id = ? AND owner_id = ?${condition}`).bind(...values), this.db.prepare("DELETE FROM tasks WHERE project_id = ? AND owner_id = ? AND NOT EXISTS (SELECT 1 FROM projects WHERE id = ? AND owner_id = ?)").bind(projectId, this.ownerId, projectId, this.ownerId)]);
		if (!deleted.meta.changes) throw new AppError("Check the current project name before deleting it.", 409);
	}
	async deleteTasksForResponse(projectId, responseId) {
		await this.db.prepare("DELETE FROM tasks WHERE project_id = ? AND response_id = ? AND owner_id = ?").bind(projectId, responseId, this.ownerId).run();
	}
	async update(projectId, expectedRevision, change, readyTaskId) {
		const previous = await this.get(projectId);
		const conflict = (revision) => new AppError(`This project changed in another window or conversation (current saved revision: ${revision}). Reload it before saving. Your current text is still here.`, 409);
		if (previous.revision !== expectedRevision) throw conflict(previous.revision);
		const changed = change(structuredClone(previous));
		if (changed.id !== previous.id || changed.createdAt !== previous.createdAt) throw new AppError("Project identity cannot be changed.");
		const project = validateProject({
			...changed,
			revision: previous.revision + 1,
			updatedAt: Date.now()
		});
		const serialised = JSON.stringify(project);
		if (new TextEncoder().encode(serialised).length > 19e5) throw new AppError("This project has reached its text-record capacity. Export it and continue in a new project. Original files do not count towards this limit.", 413);
		const taskCondition = readyTaskId ? " AND EXISTS (SELECT 1 FROM tasks WHERE id = ? AND owner_id = ? AND status = 'ready')" : "";
		const bindings = [
			project.name,
			project.revision,
			serialised,
			project.updatedAt,
			project.id,
			this.ownerId,
			expectedRevision
		];
		if (readyTaskId) bindings.push(readyTaskId, this.ownerId);
		const existing = new Set(previous.media.map((item) => item.id));
		const added = project.media.filter((item) => !existing.has(item.id)).map((item) => item.id);
		const filesCondition = added.length ? " AND NOT EXISTS (SELECT 1 FROM json_each(?) AS ids WHERE NOT EXISTS (SELECT 1 FROM media WHERE media.id = ids.value AND owner_id = ? AND project_id = ? AND object_key NOT LIKE 'removing/%'))" : "";
		if (added.length) bindings.push(JSON.stringify(added), this.ownerId, projectId);
		const write = this.db.prepare(`UPDATE projects SET name = ?, revision = ?, data = ?, updated_at = ? WHERE id = ? AND owner_id = ? AND revision = ?${taskCondition}${filesCondition}`).bind(...bindings);
		const kept = new Set(project.media.map((item) => item.id));
		const detached = previous.media.filter((item) => !kept.has(item.id)).map((item) => item.id);
		if ((detached.length ? (await this.db.batch([write, this.db.prepare(`UPDATE media SET object_key = 'removing/' || object_key
      WHERE changes() = 1 AND project_id = ? AND owner_id = ? AND id IN (SELECT value FROM json_each(?)) AND object_key NOT LIKE 'removing/%'`).bind(projectId, this.ownerId, JSON.stringify(detached))]))[0] : await write.run()).meta.changes !== 1) {
			const latest = await this.get(projectId);
			if (added.length && latest.revision === expectedRevision) throw new AppError(`An original file was removed (current saved revision: ${latest.revision}). Import it again before saving.`, 409);
			throw conflict(latest.revision);
		}
		return project;
	}
};
var partBytes = 5 * 1024 * 1024;
var hostFileSchema = object({
	download_url: string().url(),
	file_id: string().min(1).max(300),
	mime_type: string().max(120).optional(),
	file_name: string().max(160).optional()
});
var dimensionReadLimit = 256 * 1024;
function dimensions(width, height) {
	return width >= 1 && width <= 12e3 && height >= 1 && height <= 12e3 ? {
		width,
		height
	} : null;
}
function jpegDimensions(bytes) {
	if (bytes[0] !== 255 || bytes[1] !== 216) return null;
	let pos = 2;
	while (pos < bytes.length) {
		if (bytes[pos++] !== 255) return null;
		while (bytes[pos] === 255) pos++;
		if (pos >= bytes.length) return "incomplete";
		const marker = bytes[pos++];
		if (marker === 0 || marker === 217 || marker === 218) return null;
		if (marker === 1 || marker >= 208 && marker <= 216) continue;
		if (pos + 2 > bytes.length) return "incomplete";
		const length = bytes[pos] * 256 + bytes[pos + 1];
		if (length < 2) return null;
		if (pos + length > bytes.length) return "incomplete";
		if (marker >= 192 && marker <= 207 && ![
			196,
			200,
			204
		].includes(marker)) {
			if (length < 8) return null;
			return dimensions(bytes[pos + 5] * 256 + bytes[pos + 6], bytes[pos + 3] * 256 + bytes[pos + 4]);
		}
		pos += length;
	}
	return "incomplete";
}
function parseImageDimensions(bytes, mimeType) {
	if (mimeType === "image/jpeg") {
		const result = jpegDimensions(bytes);
		return result === "incomplete" ? null : result;
	}
	const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
	const tag = (pos) => String.fromCharCode(...bytes.subarray(pos, pos + 4));
	if (mimeType === "image/png" && bytes.length >= 24 && view.getUint32(0) === 2303741511 && view.getUint32(4) === 218765834 && view.getUint32(8) === 13 && tag(12) === "IHDR") return dimensions(view.getUint32(16), view.getUint32(20));
	if (mimeType !== "image/webp" || bytes.length < 25 || tag(0) !== "RIFF" || tag(8) !== "WEBP") return null;
	const chunkLength = view.getUint32(16, true);
	if (view.getUint32(4, true) < 12 + chunkLength) return null;
	switch (tag(12)) {
		case "VP8X": {
			if (bytes.length < 30 || chunkLength !== 10) return null;
			const uint24 = (pos) => view.getUint16(pos, true) + bytes[pos + 2] * 65536;
			return dimensions(uint24(24) + 1, uint24(27) + 1);
		}
		case "VP8L": {
			if (chunkLength < 5 || bytes[20] !== 47 || bytes[24] >> 5) return null;
			const bits = view.getUint32(21, true);
			return dimensions((bits & 16383) + 1, (bits >>> 14 & 16383) + 1);
		}
		case "VP8 ":
			if (bytes.length < 30 || chunkLength < 10 || bytes[20] & 1 || bytes[23] !== 157 || bytes[24] !== 1 || bytes[25] !== 42) return null;
			return dimensions(view.getUint16(26, true) & 16383, view.getUint16(28, true) & 16383);
		default: return null;
	}
}
function detectMedia(header) {
	const text = (start, end) => String.fromCharCode(...header.slice(start, end));
	if (header[0] === 137 && text(1, 4) === "PNG" && header[4] === 13 && header[5] === 10) return "image/png";
	if (header[0] === 255 && header[1] === 216 && header[2] === 255) return "image/jpeg";
	if (text(0, 4) === "RIFF" && text(8, 12) === "WEBP") return "image/webp";
	if (text(0, 4) === "RIFF" && text(8, 12) === "WAVE") return "audio/wav";
	if (text(0, 4) === "OggS") return "audio/ogg";
	if (text(0, 3) === "ID3" || header[0] === 255 && (header[1] & 224) === 224) return "audio/mpeg";
	if (text(4, 8) === "ftyp") return "audio/mp4";
	if (header[0] === 26 && header[1] === 69 && header[2] === 223 && header[3] === 163) return "audio/webm";
	throw new AppError("Choose a PNG, JPEG or WebP image, or a WAV, MP3, M4A, Ogg or WebM recording.");
}
function authorisedDownloadUrl(value) {
	const url = new URL(value);
	const allowed = ["oaiusercontent.com", "cdn.openai.com"];
	if (url.protocol !== "https:" || url.username || url.password || url.port && url.port !== "443") throw new AppError("Use a file attached to this conversation or selected in ChatGPT. External download addresses are not accepted.");
	if (!allowed.some((host) => url.hostname === host || url.hostname.endsWith(`.${host}`))) throw new AppError(`The file storage host (${url.hostname}) is not supported yet. Attach or select the file in ChatGPT, or use the workspace's file picker.`);
	return url;
}
var MediaStore = class {
	constructor(db, bucket, owner, fetchFile = fetch) {
		this.db = db;
		this.bucket = bucket;
		this.owner = owner;
		this.fetchFile = fetchFile;
		if (!owner) throw new AppError("Sign in to access your files.", 401);
	}
	async getMany(mediaIds, projectId) {
		mediaIds.forEach((value) => id.parse(value));
		if (new Set(mediaIds).size !== mediaIds.length) throw new AppError("The import contains duplicate media identifiers.");
		const { results } = await this.db.prepare(`SELECT id, name, mime_type AS mimeType, bytes, sha256 FROM media
      WHERE project_id = ? AND owner_id = ? AND object_key NOT LIKE 'removing/%'
      AND id IN (SELECT value FROM json_each(?))
      AND EXISTS (SELECT 1 FROM projects WHERE id = ? AND owner_id = ?)`).bind(projectId, this.owner, JSON.stringify(mediaIds), projectId, this.owner).all();
		if (results.length !== mediaIds.length) throw new AppError("A prepared file is unavailable in this project. Retry the import.");
		return results.map((value) => mediaSchema.parse(value));
	}
	async get(mediaId, projectId) {
		id.parse(mediaId);
		const record = await this.db.prepare("SELECT id, project_id AS projectId, name, mime_type AS mimeType, bytes, sha256, object_key AS objectKey FROM media WHERE id = ? AND owner_id = ? AND EXISTS (SELECT 1 FROM projects WHERE projects.id = media.project_id AND projects.owner_id = media.owner_id)").bind(mediaId, this.owner).first();
		if (!record || record.objectKey.startsWith("removing/") || projectId && record.projectId !== projectId) throw new AppError("This file is unavailable in your project.", 404);
		return record;
	}
	async read(mediaId, projectId, range) {
		const record = await this.get(mediaId, projectId);
		const object = await this.bucket.get(record.objectKey, range ? { range } : void 0);
		if (!object || !("body" in object)) throw new AppError("The original file is unavailable. Import it again.", 404);
		return {
			record,
			object
		};
	}
	async imageDimensions(mediaId, projectId) {
		const record = await this.get(mediaId, projectId);
		const object = await this.bucket.get(record.objectKey, { range: {
			offset: 0,
			length: Math.min(record.bytes, dimensionReadLimit)
		} });
		if (!object) throw new AppError("The original image is unavailable.", 404);
		const header = new Uint8Array(await object.arrayBuffer());
		let result = record.mimeType === "image/jpeg" ? jpegDimensions(header) : parseImageDimensions(header, record.mimeType);
		if (result === "incomplete" && record.bytes > header.length) {
			const full = await this.bucket.get(record.objectKey);
			result = full ? parseImageDimensions(new Uint8Array(await full.arrayBuffer()), record.mimeType) : null;
		}
		if (!result || result === "incomplete") throw new AppError("Choose a readable PNG, JPEG or WebP image up to 12,000 pixels in each direction.");
		return result;
	}
	async deleteOne(mediaId, projectId) {
		const row = await this.db.prepare(`UPDATE media SET object_key = CASE WHEN object_key LIKE 'removing/%' THEN object_key ELSE 'removing/' || object_key END
      WHERE id = ? AND project_id = ? AND owner_id = ? AND NOT EXISTS (
        SELECT 1 FROM projects, json_each(projects.data, '$.media') AS saved
        WHERE projects.id = ? AND projects.owner_id = ? AND json_extract(saved.value, '$.id') = ?)
      RETURNING object_key AS objectKey`).bind(mediaId, projectId, this.owner, projectId, this.owner, mediaId).first();
		if (!row) return;
		await this.bucket.delete(row.objectKey.slice(9));
		await this.db.prepare("DELETE FROM media WHERE id = ? AND project_id = ? AND owner_id = ? AND object_key = ?").bind(mediaId, projectId, this.owner, row.objectKey).run();
	}
	async deleteForProject(projectId) {
		let count = 0;
		for (;;) {
			const { results } = await this.db.prepare(`SELECT id, object_key AS objectKey FROM media WHERE project_id = ? AND owner_id = ?
        AND NOT EXISTS (SELECT 1 FROM projects WHERE id = ? AND owner_id = ?) LIMIT 500`).bind(projectId, this.owner, projectId, this.owner).all();
			if (!results.length) return count;
			await this.bucket.delete(results.map((row) => row.objectKey.replace(/^removing\//, "")));
			await this.db.prepare("DELETE FROM media WHERE project_id = ? AND owner_id = ? AND id IN (SELECT value FROM json_each(?))").bind(projectId, this.owner, JSON.stringify(results.map((row) => row.id))).run();
			count += results.length;
		}
	}
	async finishRemovals(projectId) {
		const { results } = await this.db.prepare("SELECT id FROM media WHERE project_id = ? AND owner_id = ? AND object_key LIKE 'removing/%'").bind(projectId, this.owner).all();
		for (const item of results) await this.deleteOne(item.id, projectId);
	}
	async save(projectId, name, body, declaredSize) {
		await new ProjectStore(this.db, this.owner).get(projectId);
		if (declaredSize && declaredSize > 67108864) throw new AppError("Each original file can be up to 64 MiB.", 413);
		const mediaId = crypto.randomUUID();
		const objectKey = `originals/${this.owner}/${projectId}/${mediaId}`;
		const hash = createHash("sha256");
		const reader = body.getReader();
		let upload;
		let total = 0;
		let buffer = new Uint8Array(partBytes);
		let buffered = 0;
		let mimeType = "";
		const parts = [];
		try {
			while (true) {
				const { done, value } = await reader.read();
				if (done) break;
				total += value.byteLength;
				if (total > 67108864) throw new AppError("Each original file can be up to 64 MiB.", 413);
				hash.update(value);
				let offset = 0;
				while (offset < value.byteLength) {
					const length = Math.min(partBytes - buffered, value.byteLength - offset);
					buffer.set(value.subarray(offset, offset + length), buffered);
					buffered += length;
					offset += length;
					if (!mimeType && buffered >= 16) mimeType = detectMedia(buffer.subarray(0, buffered));
					if (buffered === partBytes) {
						upload ??= await this.bucket.createMultipartUpload(objectKey, { httpMetadata: { contentType: mimeType } });
						parts.push(await upload.uploadPart(parts.length + 1, buffer));
						buffer = new Uint8Array(partBytes);
						buffered = 0;
					}
				}
			}
			if (!total || !mimeType) throw new AppError("This file is empty or its format is not supported.");
			if (declaredSize && declaredSize !== total) throw new AppError("The upload was interrupted. Please try the original file again.");
			const sha256 = hash.digest("hex");
			if (upload) {
				if (buffered) parts.push(await upload.uploadPart(parts.length + 1, buffer.subarray(0, buffered)));
				await upload.complete(parts);
			} else await this.bucket.put(objectKey, buffer.subarray(0, buffered), {
				sha256,
				httpMetadata: { contentType: mimeType }
			});
			const record = mediaSchema.parse({
				id: mediaId,
				name: name.replace(/[\x00-\x1f/\\]/g, "_").slice(0, 160) || "Imported file",
				mimeType,
				bytes: total,
				sha256
			});
			if (!(await this.db.prepare("INSERT INTO media (id, owner_id, project_id, name, mime_type, bytes, sha256, object_key, created_at) SELECT ?, ?, ?, ?, ?, ?, ?, ?, ? WHERE EXISTS (SELECT 1 FROM projects WHERE id = ? AND owner_id = ?)").bind(record.id, this.owner, projectId, record.name, mimeType, total, sha256, objectKey, Date.now(), projectId, this.owner).run()).meta.changes) throw new AppError("The project was deleted before the file could be saved.", 404);
			return record;
		} catch (error) {
			await reader.cancel().catch(() => {});
			if (upload) await upload.abort().catch(() => {});
			await this.bucket.delete(objectKey).catch(() => {});
			throw error;
		} finally {
			reader.releaseLock();
		}
	}
	async importHostFile(projectId, file) {
		await new ProjectStore(this.db, this.owner).get(projectId);
		let url = authorisedDownloadUrl(file.download_url);
		const signal = AbortSignal.timeout(6e4);
		for (let redirects = 0; redirects <= 3; redirects++) {
			let response;
			try {
				response = await this.fetchFile(url, {
					redirect: "manual",
					signal
				});
			} catch {
				throw new AppError(`The workspace could not reach ChatGPT file storage (${url.hostname}). Attach or select the file again, or use the workspace's file picker.`, 502);
			}
			if ([
				301,
				302,
				303,
				307,
				308
			].includes(response.status)) {
				await response.body?.cancel();
				const location = response.headers.get("location");
				if (!location || redirects === 3) throw new AppError("The ChatGPT file link redirected too many times or was incomplete. Attach or select the file again.");
				url = authorisedDownloadUrl(new URL(location, url).href);
				continue;
			}
			if (!response.ok || !response.body) {
				await response.body?.cancel();
				throw new AppError(`The ChatGPT file link could not be opened (HTTP ${response.status}). Attach or select the file again.`, 400);
			}
			return this.save(projectId, file.file_name ?? "Imported file", response.body, Number(response.headers.get("content-length")) || void 0);
		}
		throw new AppError("Attach or select the file again.");
	}
	async readChunk(mediaId, projectId, offset) {
		const record = await this.get(mediaId, projectId);
		if (offset < 0 || offset >= record.bytes) throw new AppError("This file position is outside the original.");
		const length = Math.min(512 * 1024, record.bytes - offset);
		const object = await this.bucket.get(record.objectKey, { range: {
			offset,
			length
		} });
		if (!object) throw new AppError("This file is unavailable.", 404);
		return {
			media: mediaSchema.parse(record),
			offset,
			nextOffset: offset + length,
			base64: Buffer.from(await object.arrayBuffer()).toString("base64")
		};
	}
};
//#endregion
//#region lib/transcription.ts
var transcriptionModel = "gpt-transcribe";
var transcriptionRate = .0045;
var taskColumns = "id, project_id AS projectId, response_id AS responseId, source_transcript_id AS sourceTranscriptId, status, result, error, created_at AS createdAt, updated_at AS updatedAt";
/** A plain message for an OpenAI error response. `task` names the work in messages, such as "transcription". */
async function providerFailure(response, task = "transcription") {
	const payload = await response.json().catch(() => null);
	const parsed = object({ error: object({
		code: string().nullable().optional(),
		type: string().optional()
	}) }).safeParse(payload);
	const code = parsed.success ? parsed.data.error.code ?? parsed.data.error.type : void 0;
	const messages = {
		credit_balance_exhausted: "The OpenAI prepaid credit balance is exhausted. Add API credits before retrying.",
		project_spend_limit_exceeded: "The OpenAI project has reached its spending limit. Check the project's billing limit before retrying.",
		organization_spend_limit_exceeded: "The OpenAI organisation has reached its spending limit. Check its billing settings before retrying.",
		organization_usage_limit_exceeded: "The OpenAI organisation has reached its approved usage limit. Check its API limits before retrying.",
		usage_limit_exceeded: "The OpenAI account has reached a billing or usage limit. Check its credits and limits before retrying.",
		insufficient_quota: "The OpenAI account has no available API quota. Check its credits and spending limits before retrying.",
		rate_limit_exceeded: `OpenAI temporarily limited ${task} requests. Wait a minute before trying again.`,
		slow_down: `OpenAI temporarily limited ${task} requests. Wait a minute before trying again.`
	};
	if (code && messages[code]) return new AppError(messages[code], 502);
	if (response.status === 401) return new AppError("OpenAI did not accept the configured API key. The workspace owner needs to check the connection.", 502);
	if (response.status === 429) return new AppError(`The ${task} service has reached its rate or billing limit. Check the provider account before retrying.`, 502);
	return new AppError(`The ${task} provider returned an error (${response.status}). Your saved material is unchanged.`, 502);
}
var TranscriptionService = class {
	constructor(db, owner, files, key, enabled = false, request = fetch, local) {
		this.db = db;
		this.owner = owner;
		this.files = files;
		this.key = key;
		this.enabled = enabled;
		this.request = request;
		this.local = local;
		this.activeLocal = /* @__PURE__ */ new Map();
	}
	get capabilities() {
		if (this.local) return {
			available: this.local.available,
			provider: "Local",
			model: this.local.model,
			ratePerMinuteUsd: 0,
			maximumMinutes: 5
		};
		return {
			available: Boolean(this.key && this.enabled),
			provider: "OpenAI",
			model: transcriptionModel,
			ratePerMinuteUsd: transcriptionRate,
			rateChecked: "2026-11-21",
			maximumMinutes: 5
		};
	}
	async list(projectId) {
		await new ProjectStore(this.db, this.owner).get(projectId);
		return (await this.db.prepare(`SELECT ${taskColumns} FROM tasks WHERE project_id = ? AND owner_id = ? ORDER BY created_at DESC LIMIT 100`).bind(projectId, this.owner).all()).results.map(({ result, ...task }) => ({
			...task,
			hasResult: Boolean(result),
			status: task.status === "running" && Date.now() - task.updatedAt > 10 * 6e4 ? "interrupted" : task.status
		}));
	}
	async get(taskId) {
		return this.db.prepare(`SELECT ${taskColumns} FROM tasks WHERE id = ? AND owner_id = ?`).bind(taskId, this.owner).first();
	}
	async result(taskId) {
		const task = await this.get(taskId);
		if (!task || !task.result || task.status === "cancelled") throw new AppError("A completed transcription is not available for this task.", 404);
		return {
			taskId,
			projectId: task.projectId,
			responseId: task.responseId,
			status: task.status,
			result: JSON.parse(task.result)
		};
	}
	async applyResult(taskId, expectedTranscriptId) {
		const task = await this.get(taskId);
		if (!task || !task.result || task.status === "cancelled") throw new AppError("A completed transcription is not available for this task.", 404);
		return this.apply(task, expectedTranscriptId);
	}
	async cancel(taskId) {
		const task = await this.get(taskId);
		if (!task) throw new AppError("This transcription task is unavailable.", 404);
		await this.db.prepare("UPDATE tasks SET status = 'cancelled', updated_at = ? WHERE id = ? AND owner_id = ? AND status IN ('running', 'ready')").bind(Date.now(), taskId, this.owner).run();
		this.activeLocal.get(taskId)?.abort();
		if ((await new ProjectStore(this.db, this.owner).get(task.projectId)).responses.some((response) => response.transcripts.some((transcript) => transcript.id === taskId))) {
			await this.db.prepare("UPDATE tasks SET status = 'succeeded', updated_at = ? WHERE id = ? AND owner_id = ?").bind(Date.now(), taskId, this.owner).run();
			return {
				taskId,
				message: "The transcription finished before cancellation. Its saved transcript remains available."
			};
		}
		return {
			taskId,
			message: this.local ? "Transcription stopped. The saved recording is available." : "The task will not add a transcript. A provider request already in progress may still be charged."
		};
	}
	async run(projectId, responseId, taskId) {
		const response = (await new ProjectStore(this.db, this.owner).get(projectId)).responses.find((item) => item.id === responseId);
		if (!response?.mediaId) throw new AppError("Choose a response with a saved original recording.");
		const existing = await this.get(taskId);
		if (existing) {
			if (existing.projectId !== projectId || existing.responseId !== responseId) throw new AppError("This task belongs to another source.", 409);
			if (existing.result && existing.status !== "cancelled") return this.apply(existing);
			if (existing.status === "running") throw new AppError("This request is already running. Refresh its task status before starting another transcription.", 409);
			throw new AppError(existing.error ?? "This task did not complete. Start a new transcription to try again.", 409);
		}
		if (!this.capabilities.available) throw new AppError(this.local ? "Set up a local transcription executable and model. Your recording is saved." : "The workspace owner needs to connect and enable the transcription service.", 503);
		const { record, object: object$1 } = await this.files.read(response.mediaId, projectId);
		if (!record.mimeType.startsWith("audio/")) throw new AppError("This original is not an audio recording.");
		if (!this.local && record.bytes > 25 * 1e3 * 1e3) throw new AppError("This original is larger than the transcription provider's 25 MB limit. Import a compressed copy of the recording for transcription; keep the original in this project.");
		await this.db.prepare("UPDATE tasks SET status = 'interrupted', error = 'The request was interrupted. A provider charge may still apply.', updated_at = ? WHERE owner_id = ? AND status = 'running' AND updated_at < ?").bind(Date.now(), this.owner, Date.now() - 10 * 6e4).run();
		if (await this.db.prepare("SELECT id FROM tasks WHERE owner_id = ? AND status = 'running' LIMIT 1").bind(this.owner).first()) throw new AppError("A recording is already being transcribed. Wait for it to finish before starting another.", 409);
		const now = Date.now();
		if ((await this.db.prepare("INSERT OR IGNORE INTO tasks (id, owner_id, project_id, response_id, source_transcript_id, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, 'running', ?, ?)").bind(taskId, this.owner, projectId, responseId, response.transcripts.at(-1)?.id ?? null, now, now).run()).meta.changes !== 1) throw new AppError("This transcription has already been requested. Refresh the task status.", 409);
		try {
			let text;
			if (this.local) {
				const controller = new AbortController();
				this.activeLocal.set(taskId, controller);
				text = string().trim().min(1).max(12e3).parse(await this.local.run(object$1.body, record.mimeType, controller.signal));
			} else {
				const body = new FormData();
				body.append("model", transcriptionModel);
				body.append("file", new Blob([await object$1.arrayBuffer()], { type: record.mimeType }), record.name);
				const result = await this.request("https://api.openai.com/v1/audio/transcriptions", {
					method: "POST",
					headers: { Authorization: `Bearer ${this.key}` },
					body,
					signal: AbortSignal.timeout(15e4)
				});
				if (!result.ok) throw await providerFailure(result);
				text = object({ text: string().min(1).max(12e3) }).parse(await result.json()).text;
			}
			if ((await this.db.prepare("UPDATE tasks SET status = 'ready', result = ?, updated_at = ? WHERE id = ? AND owner_id = ? AND status = 'running'").bind(JSON.stringify({
				text,
				model: this.capabilities.model
			}), Date.now(), taskId, this.owner).run()).meta.changes !== 1) throw new AppError("The transcription was cancelled. Its result has not been added to the project.", 409);
			return await this.apply(await this.get(taskId));
		} catch (error) {
			const message = error instanceof AppError ? error.message : "The transcription connection was interrupted. Check task status before retrying; the provider may already have processed the request.";
			await this.db.prepare("UPDATE tasks SET status = 'failed', error = ?, updated_at = ? WHERE id = ? AND owner_id = ? AND status = 'running'").bind(message, Date.now(), taskId, this.owner).run();
			throw new AppError(message, error instanceof AppError ? error.status : 502);
		} finally {
			this.activeLocal.delete(taskId);
		}
	}
	async apply(task, expectedTranscriptId = task.sourceTranscriptId) {
		const store = new ProjectStore(this.db, this.owner);
		const result = object({
			text: string().min(1).max(12e3),
			model: string()
		}).parse(JSON.parse(task.result));
		for (let attempt = 0; attempt < 3; attempt++) {
			if ((await this.get(task.id))?.status === "cancelled") throw new AppError("This task was cancelled and cannot add a transcript.", 409);
			const current = await store.get(task.projectId);
			const response = current.responses.find((item) => item.id === task.responseId);
			if (!response) throw new AppError("The response is unavailable; the transcription result remains saved in its task.", 409);
			if (response.transcripts.some((item) => item.id === task.id)) {
				await this.db.prepare("UPDATE tasks SET status = 'succeeded', updated_at = ? WHERE id = ? AND owner_id = ?").bind(Date.now(), task.id, this.owner).run();
				return current;
			}
			if ((response.transcripts.at(-1)?.id ?? null) !== expectedTranscriptId) throw new AppError("This response was edited while transcription was running. The completed result is saved in its task; review the current source before applying it.", 409);
			try {
				const project = await store.update(task.projectId, current.revision, (value) => {
					value.responses.find((item) => item.id === task.responseId).transcripts.push(transcriptSchema.parse({
						id: task.id,
						createdAt: Date.now(),
						text: result.text,
						origin: "transcribed",
						parentId: expectedTranscriptId,
						model: result.model,
						segments: []
					}));
					return value;
				}, task.id);
				await this.db.prepare("UPDATE tasks SET status = 'succeeded', updated_at = ? WHERE id = ? AND owner_id = ?").bind(Date.now(), task.id, this.owner).run();
				return project;
			} catch (error) {
				if (!(error instanceof AppError && error.status === 409) || attempt === 2) throw error;
			}
		}
		throw new AppError("The transcript is ready but could not yet be attached. Refresh and retry the same task.", 409);
	}
};
//#endregion
//#region generated/starter-assets.ts
var starterAssets = {
	"photo": {
		"filename": "whitehawk-1930.jpg",
		"mimeType": "image/jpeg",
		"base64": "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"
	},
	"artwork": {
		"filename": "imagined-hill.jpg",
		"mimeType": "image/jpeg",
		"base64": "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"
	},
	"prompt": "Use case: illustration-story\nAsset type: a saved imaginative artwork for the Parallel Worlds workflow verification, not interface decoration.\nPrimary request: A small group of contemporary friends gather on a grassy hill, sharing stories and feeling connected to the place. Broad curving bands in the grass suggest the rhythms observed in an old aerial photograph of Whitehawk, without presenting an archaeological reconstruction.\nStyle/medium: expressive watercolour and coloured-pencil illustration on textured paper, clearly an imagined scene.\nComposition/framing: landscape composition, the hill and open sky remain spacious; people sit together naturally and look towards one another.\nLighting/mood: gentle late-afternoon light, warm and thoughtful.\nConstraints: no captions, no lettering, no logos. Do not depict claimed ancient buildings, excavated features or historical facts. This is a synthetic test artwork, not a participant's actual creation.\n"
};
//#endregion
//#region lib/starter.ts
async function createStarterProject(store, files, name = "Whitehawk Camp · Starter Demo") {
	const empty = await store.create(createProject(name));
	const uploaded = [];
	const saveImage = async (asset) => {
		const bytes = Uint8Array.from(Buffer.from(asset.base64, "base64"));
		const size = parseImageDimensions(bytes, asset.mimeType);
		if (!size) throw new AppError("A starter image could not be read.", 500);
		const media = await files.save(empty.id, asset.filename, new Blob([bytes]).stream(), bytes.length);
		uploaded.push(media.id);
		return {
			media,
			size
		};
	};
	try {
		const photo = await saveImage(starterAssets.photo);
		const artwork = await saveImage(starterAssets.artwork);
		return await store.update(empty.id, empty.revision, (project) => {
			const imageId = crypto.randomUUID();
			const observationId = crypto.randomUUID();
			const now = Date.now();
			project.starter = "whitehawk";
			project.media.push(photo.media, artwork.media);
			project.images.push({
				id: imageId,
				title: "Whitehawk Camp from the air",
				date: "1930",
				origin: "imported",
				sourceNote: "Anonymous aerial photograph in R. P. Ross Williamson (1930), Sussex Archaeological Collections 71. Resized from the tonally corrected Wikimedia Commons copy, listed there as public domain.",
				mediaId: photo.media.id,
				samplePath: null,
				alignmentGroup: null,
				...photo.size
			});
			project.observations.push({
				id: observationId,
				title: "Curving bands on the hill",
				origin: "recorded",
				description: "Trace the pale and dark bands around the slope. Where can you follow the same curve?",
				alternative: "Wear beside the path crossing the lower slope could account for the pale band here.",
				location: {
					x: .48,
					y: .59
				},
				bounds: [
					.34,
					.38,
					.65,
					.69
				],
				imageIds: [imageId],
				reviews: []
			});
			project.analyses.push({
				id: crypto.randomUUID(),
				question: "What can we read from the curved bands?",
				summary: "The photograph gives us a place to look for possible earthworks.",
				observations: ["Several changes in tone follow the shape of the hill."],
				limitations: ["At the lower bend, the band meets a pale path and its edge becomes hard to follow."],
				imageIds: [imageId],
				observationId,
				model: null,
				origin: "recorded",
				createdAt: now
			});
			project.artworks.push({
				id: crypto.randomUUID(),
				title: "Stories on the hill",
				idea: "Imagine friends gathering to share stories on the grass.",
				description: "An imaginative demonstration inspired by the curves in the aerial photograph.",
				versions: [{
					id: crypto.randomUUID(),
					createdAt: now,
					mediaId: artwork.media.id,
					origin: "generated",
					prompt: starterAssets.prompt,
					referenceImageId: imageId,
					parentVersionId: null,
					model: null,
					description: "The historical photograph informed the written brief. The original generation used that brief without the photograph's pixels."
				}]
			});
			const quotations = [{
				name: "Participant A (demo)",
				text: "Walking up the hill reminds me of taking the long way home with my sister.",
				passage: "taking the long way home with my sister"
			}, {
				name: "Participant B (demo)",
				text: "I imagine stopping on the grass with friends and listening to their stories.",
				passage: "listening to their stories"
			}].map((example) => {
				const response = writtenResponse(example.name, example.text, true);
				project.responses.push(response);
				return resolveQuotation(project, {
					responseId: response.id,
					transcriptId: response.transcripts[0].id,
					text: example.passage
				});
			});
			project.themes.push({
				id: crypto.randomUUID(),
				title: "Spending time together",
				origin: "ai",
				interpretation: "This example suggestion links two invented responses through the company people describe.",
				lifeConnection: "Both passages bring an everyday shared activity to mind.",
				quotations,
				createdAt: now
			});
			return project;
		});
	} catch (error) {
		try {
			await store.delete(empty.id, empty.name, empty.revision);
		} catch (cleanupError) {
			if (!(cleanupError instanceof AppError && cleanupError.status === 409)) throw cleanupError;
		}
		for (const id of uploaded) await files.deleteOne(id, empty.id);
		throw error;
	}
}
//#endregion
//#region lib/tools.ts
var projectId = object({ projectId: id });
var edit = projectId.extend({ expectedRevision: number().int().nonnegative() });
var nameField = string().trim().min(1).max(160);
var imageDetails = object({
	title: nameField,
	date: string().max(32).default(""),
	sourceNote: string().max(12e3).default(""),
	importKey: string().regex(/^[a-f0-9]{64}$/).optional()
});
var alignment = object({
	aligned: boolean().default(false),
	alignWithImageId: id.optional()
});
var dimension = number().int().min(1).max(12e3).optional();
var artworkVersionAttachment = object({
	artworkId: id.optional(),
	title: nameField.optional(),
	idea: string().max(12e3).default(""),
	artworkDescription: string().max(12e3).default(""),
	origin: _enum(["imported", "generated"]).default("generated"),
	prompt: string().max(12e3).default(""),
	referenceImageId: id.nullable().default(null),
	parentVersionId: id.nullable().default(null),
	model: string().max(160).nullable().default(null),
	description: string().max(12e3).default("")
});
var writtenResponseItem = object({
	name: nameField,
	text: string().min(1).max(12e3).refine((value) => value.trim().length > 0, "Response text cannot be blank."),
	synthetic: boolean().default(false)
});
var organisedTheme = object({
	title: nameField,
	summary: string().max(2e3).default(""),
	responses: array(object({
		responseId: id,
		quote: string().max(2e3).optional()
	})).min(1).max(1e3)
});
var toolSpecs = {
	save_prepared_raster: {
		title: "Save a locally prepared TIFF",
		description: "Attach a preview, complete detail grid, optional British National Grid georeferencing and source metadata prepared on the user's device. Overlapping georeferenced rasters join one coordinates alignment group automatically. The original TIFF stays on that device.",
		schema: edit.extend(imageDetails.shape).extend({
			mediaId: id,
			width: dimension,
			height: dimension,
			raster: rasterSourceSchema,
			geo: imageGeoSchema.optional()
		}),
		readOnly: false,
		appOnly: true
	},
	set_image_geo: {
		title: "Record raster georeferencing",
		description: "Attach computed British National Grid georeferencing to a previously imported TIFF and join an overlapping coordinates alignment group without re-importing.",
		schema: edit.extend({
			imageId: id,
			geo: imageGeoSchema
		}),
		readOnly: false,
		appOnly: true
	},
	set_image_offset: {
		title: "Adjust raster alignment offset",
		description: "Save or reset a manual alignment offset in metres east and north on a georeferenced survey image. Set east=0 and north=0 to reset.",
		schema: edit.extend({
			imageId: id,
			east: imageOffsetSchema.shape.east,
			north: imageOffsetSchema.shape.north
		}),
		readOnly: false
	},
	discard_import_files: {
		title: "Discard unfinished import files",
		description: "Remove only uploaded temporary files that are not referenced by saved project records. Used to clean up a cancelled or duplicate import.",
		schema: projectId.extend({ mediaIds: array(id).max(1500) }),
		readOnly: false,
		appOnly: true
	},
	list_image_tiles: {
		title: "List saved image detail tiles",
		description: "List saved full resolution TIFF detail tiles with their original pixel windows and normalised bounds. Read the preview first, then inspect relevant tiles with read_image_tile. The original TIFF is retained locally.",
		schema: projectId.extend({
			imageId: id,
			offset: number().int().nonnegative().default(0),
			limit: number().int().min(1).max(32).default(16)
		}),
		readOnly: true
	},
	read_image_tile: {
		title: "View saved image detail",
		description: "Read the actual pixels of one saved TIFF detail tile. Returns its original pixel window and image dimensions. To mark a point or area within this tile, use record_observation with tileIndex and x/y or bounds [left, top, right, bottom] normalised to this tile; it converts them to the complete image.",
		schema: projectId.extend({
			imageId: id,
			tileIndex: number().int().nonnegative()
		}),
		readOnly: true
	},
	get_capabilities: {
		title: "Check processing availability",
		description: "Check which processing services are connected, their actual model and configured price. This does not start processing or incur a charge.",
		schema: object({}),
		readOnly: true
	},
	transcribe_response: {
		title: "Transcribe a saved recording",
		description: "Send a saved, approved recording to OpenAI for transcription using the configured paid API. Requires the user's approval for this recording and charge. Use a fresh taskId for a new request and the same taskId when checking or retrying an uncertain result, to avoid duplicate billing.",
		schema: projectId.extend({
			responseId: id,
			taskId: id,
			processingApproved: literal(true)
		}),
		readOnly: false,
		openWorld: true
	},
	list_transcription_tasks: {
		title: "Check transcription tasks",
		description: "Read saved transcription task status before retrying an interrupted request.",
		schema: projectId,
		readOnly: true
	},
	cancel_transcription: {
		title: "Cancel a transcription result",
		description: "Prevent a running transcription from being attached. A provider call already in progress may still be charged.",
		schema: object({ taskId: id }),
		readOnly: false
	},
	read_transcription_result: {
		title: "Read a completed transcription result",
		description: "Read a completed, saved provider result without making another paid request. Use when project edits prevented the result from attaching automatically.",
		schema: object({ taskId: id }),
		readOnly: true
	},
	apply_transcription_result: {
		title: "Apply a reviewed transcription result",
		description: "Append an already completed transcription after the user reviews it against the current version. No provider call occurs. Supply the current latest transcript ID, or null when no transcript exists.",
		schema: object({
			taskId: id,
			expectedTranscriptId: id.nullable()
		}),
		readOnly: false
	},
	open_workspace: {
		title: "Open Parallel Worlds",
		description: "Open a saved project in Explore images, Create, Responses or its report. Supply the observation, artwork or response ID to show a particular item.",
		schema: object({
			projectId: id.optional(),
			view: _enum([
				"explore",
				"create",
				"responses",
				"report"
			]).optional(),
			observationId: id.optional(),
			artworkId: id.optional(),
			responseId: id.optional()
		}),
		readOnly: true,
		render: true
	},
	create_starter_project: {
		title: "Try the Whitehawk starter demo",
		description: "Create and open a private practice project with a public 1930 photograph, an imaginative artwork and two synthetic written responses.",
		schema: object({ name: nameField.optional() }),
		readOnly: false,
		destructive: false,
		render: true
	},
	delete_project: {
		title: "Delete a project",
		description: "Permanently delete the named project, including its originals and tasks. Ask the user to confirm the exact project name before calling.",
		schema: projectId.extend({ confirmName: nameField }),
		readOnly: false,
		destructive: true
	},
	remove_image: {
		title: "Remove a source image",
		description: "After explicit confirmation, remove the image, its links and any observations or interpretations that lose their last source. An original used elsewhere in the project is kept.",
		schema: edit.extend({ imageId: id }),
		readOnly: false,
		destructive: true
	},
	remove_observation: {
		title: "Remove an observation",
		description: "After explicit confirmation, remove the observation from the project while keeping all source images and saved interpretations intact.",
		schema: edit.extend({ observationId: id }),
		readOnly: false,
		destructive: true
	},
	remove_image_analysis: {
		title: "Remove an image interpretation",
		description: "After explicit confirmation, remove one saved interpretation.",
		schema: edit.extend({ analysisId: id }),
		readOnly: false,
		destructive: true,
		appOnly: true
	},
	restore_image_analysis: {
		title: "Restore an image interpretation",
		description: "Restore one recently removed interpretation.",
		schema: edit.extend({ analysisId: id }),
		readOnly: false,
		appOnly: true
	},
	remove_artwork: {
		title: "Remove an artwork",
		description: "After explicit confirmation, remove the artwork and all of its versions. Any image file still referenced elsewhere in the project is kept.",
		schema: edit.extend({ artworkId: id }),
		readOnly: false,
		destructive: true
	},
	remove_response: {
		title: "Remove a participant response",
		description: "After explicit confirmation, remove the response, its versions, tasks and quotations. Themes that lose their last quotation are removed.",
		schema: edit.extend({ responseId: id }),
		readOnly: false,
		destructive: true
	},
	list_projects: {
		title: "List saved projects",
		description: "List the current user's saved Parallel Worlds projects, including IDs needed to reopen them.",
		schema: object({}),
		readOnly: true
	},
	create_project: {
		title: "Create a project",
		description: "Create a separate project for the user's real source materials, artwork and participant responses.",
		schema: object({ name: string().trim().min(1).max(160) }),
		readOnly: false
	},
	get_project: {
		title: "Read a project",
		description: "Read a saved project and its current revision before editing. Project media and full source text are available through focused source tools.",
		schema: projectId,
		readOnly: true
	},
	restore_project: {
		title: "Restore a portable project",
		description: "Restore validated project records into a new empty project after uploading and checking every original file. Preserves transcript versions, exact quotations and artwork lineage. Existing projects cannot be replaced.",
		schema: edit.extend({
			archive: projectSchema,
			mediaMap: array(object({
				originalId: id,
				importedId: id
			})).max(5e3)
		}),
		readOnly: false,
		appOnly: true
	},
	import_media_file: {
		title: "Import an approved file",
		description: "Save an authorised conversation attachment. For a survey photograph, supply addAsImage to add it to Explore images in this call. For a generated or participant artwork, supply addAsArtworkVersion to attach it to an existing artwork or create a new artwork in one call. Omit both for an audio recording.",
		schema: projectId.extend({
			file: hostFileSchema,
			materialAuthorised: literal(true),
			addAsImage: imageDetails.partial({ title: true }).extend(alignment.shape).optional(),
			addAsArtworkVersion: artworkVersionAttachment.optional()
		}),
		readOnly: false,
		fileParams: ["file"]
	},
	read_media_chunk: {
		title: "Read part of an original file",
		description: "Read a bounded part of an original file for the visual workspace or a portable project download.",
		schema: projectId.extend({
			mediaId: id,
			offset: number().int().nonnegative().default(0)
		}),
		readOnly: true,
		appOnly: true
	},
	read_image: {
		title: "View a source image",
		description: "Read the actual pixels of an imported source or artwork image before interpreting it. Returns an image content block, not just a title or description.",
		schema: projectId.extend({ mediaId: id }),
		readOnly: true
	},
	add_images: {
		title: "Add survey images",
		description: "Attach one to six saved images. Missing dimensions are read from the originals. Set aligned or alignWithImageId only after the user confirms common coverage and matching pixel positions.",
		schema: edit.extend({
			images: array(imageDetails.extend({
				mediaId: id,
				width: dimension,
				height: dimension
			})).min(1).max(6),
			...alignment.shape
		}),
		readOnly: false
	},
	set_image_alignment: {
		title: "Set image alignment",
		description: "Record or clear alignment between survey images. For georeferenced images, aligned=true puts them into one coordinates alignment group without equal pixel dimensions; for images without coordinates, requires matching pixel dimensions and user confirmation.",
		schema: edit.extend({
			imageIds: array(id).min(2).max(6),
			aligned: boolean()
		}),
		readOnly: false,
		destructive: false
	},
	import_audio_response: {
		title: "Save a recorded response",
		description: "Attach a previously uploaded recording to a response. Preserve the original audio. durationMs must be the measured duration, at most five minutes. Mark synthetic demonstration recordings explicitly. This does not yet transcribe it.",
		schema: edit.extend({
			mediaId: id,
			name: string().min(1).max(160),
			durationMs: number().int().positive().max(3e5),
			synthetic: boolean().default(false)
		}),
		readOnly: false
	},
	save_transcription: {
		title: "Save an audio transcription",
		description: "Save text produced by listening to the original audio or by a real transcription tool. Never reconstruct speech from a description or infer missing words. Preserve the source, actual provider and available timed segments.",
		schema: edit.extend({
			responseId: id,
			text: string().min(1).max(12e3),
			model: string().max(160).nullable(),
			segments: transcriptSchema.shape.segments.default([])
		}),
		readOnly: false
	},
	rename_project: {
		title: "Rename a project",
		description: "Change the title of the user's project.",
		schema: edit.extend({ name: string().trim().min(1).max(160) }),
		readOnly: false
	},
	record_observation: {
		title: "Add an observation",
		description: "Record an observation at a normalised image position, with an optional bounding box [left, top, right, bottom] to outline a curve, linear bank/ditch or patch. Use origin=human for the user's observation and origin=ai for a suggested candidate area after inspecting actual image pixels. When tileIndex is supplied, use one image ID and coordinates relative to that saved detail tile; the tool converts both point and bounds to the complete image. If x and y are omitted when bounds is given, the marker is placed at the centre of bounds. Keep alternative explanations specific to the visible trace.",
		schema: edit.extend({
			title: string().min(1).max(160),
			description: string().max(3e3),
			origin: _enum(["human", "ai"]).default("human"),
			alternative: string().max(3e3).default(""),
			x: number().min(0).max(1).optional(),
			y: number().min(0).max(1).optional(),
			bounds: observationBoundsSchema.optional(),
			imageIds: array(id).min(1).max(6),
			tileIndex: number().int().nonnegative().optional()
		}),
		readOnly: false
	},
	create_artwork: {
		title: "Start an artwork",
		description: "Create an imaginative artwork record with the participant's idea and description. This does not generate an image or incur a charge.",
		schema: edit.extend({
			title: string().min(1).max(160),
			idea: string().max(12e3),
			description: string().max(12e3).default("")
		}),
		readOnly: false
	},
	get_artwork: {
		title: "Read artwork and references",
		description: "Read the participant's saved idea, description, version lineage, exact prompts and reference image identifiers before developing an artwork.",
		schema: projectId.extend({ artworkId: id }),
		readOnly: true
	},
	update_artwork: {
		title: "Save an artwork description",
		description: "Save the participant's idea, title or interpretation of an artwork while preserving its image versions.",
		schema: edit.extend({
			artworkId: id,
			title: string().min(1).max(160),
			idea: string().max(12e3),
			description: string().max(12e3)
		}),
		readOnly: false
	},
	add_artwork_version: {
		title: "Save an artwork version",
		description: "Attach an already imported or generated image to an artwork. Upload the media first. Preserve the exact source image or earlier version, prompt and known model; never invent generation metadata.",
		schema: edit.extend({
			artworkId: id,
			version: artworkVersionSchema.omit({
				id: true,
				createdAt: true
			})
		}),
		readOnly: false
	},
	import_text_response: {
		title: "Import a written response",
		description: "Save a participant's written response as original text. Use synthetic=true only for invented demonstration text. Do not fabricate participant testimony.",
		schema: edit.extend({
			name: string().min(1).max(160),
			text: string().min(1).max(12e3),
			synthetic: boolean().default(false)
		}),
		readOnly: false
	},
	import_text_responses: {
		title: "Import written responses",
		description: "Save up to 50 written participant responses in one call, preserving each person's exact wording. A response whose label and text already exist in the project is skipped. Use synthetic=true only for invented demonstration text. After importing, organise themes across all responses with save_themes.",
		schema: edit.extend({ responses: array(writtenResponseItem).min(1).max(50) }),
		readOnly: false
	},
	rename_response: {
		title: "Rename a participant response",
		description: "Update a response label, for example to replace a name with an anonymous participant code, while keeping all transcripts, recordings and quotations intact.",
		schema: edit.extend({
			responseId: id,
			name: nameField
		}),
		readOnly: false
	},
	save_transcript: {
		title: "Save a transcript correction",
		description: "Append a correction of the latest saved transcript. Preserve the original and all quotations that refer to earlier text.",
		schema: edit.extend({
			responseId: id,
			transcriptId: id,
			text: string().max(12e3)
		}),
		readOnly: false
	},
	save_themes: {
		title: "Save organised themes",
		description: "Organise every participant response into themes in one call. Read all responses with get_response_sources first. This replaces any themes already saved, so always send the complete set. Give each theme a short title, a one or two sentence summary and every response that belongs to it; a response may belong to several themes, and responses that fit no theme are left out. Add a short verbatim quote from each response when one shows the link; the saved wording is always taken from the response itself, and if a quote cannot be found the whole response is linked instead. Themes are interpretations, not evidence of wellbeing.",
		schema: edit.extend({ themes: array(organisedTheme).max(30) }),
		readOnly: false
	},
	save_image_analysis: {
		title: "Save an image interpretation",
		description: "Save an interpretation after reading the source images. Keep observations, uncertainty and image-specific limitations concise and concrete rather than repeating generic disclaimers.",
		schema: edit.extend({ analysis: analysisSchema.omit({
			id: true,
			createdAt: true
		}) }),
		readOnly: false
	},
	get_response_sources: {
		title: "Read response sources",
		description: "Read original and corrected text for selected participant responses, with the stable source IDs needed for exact quotations. Use before suggesting themes.",
		schema: projectId.extend({ responseIds: array(id).min(1).max(20) }),
		readOnly: true
	},
	get_imagery_context: {
		title: "Read image context",
		description: "Read source metadata, saved observations and interpretations for selected images. This does not itself inspect image pixels. Open the image files before interpreting them.",
		schema: projectId.extend({
			imageIds: array(id).min(1).max(6),
			observationId: id.optional()
		}),
		readOnly: true
	}
};
function validateGeoFootprint(width, height, geo) {
	const fp = gridFootprint(width, height, geo.pixelToGrid);
	if (Math.max(fp.widthM, fp.heightM) > 1e4) throw new AppError("The raster footprint exceeds the 10 km limit for automatic coordinate alignment.");
	return fp;
}
function autoGroupGeoreferenced(project, target) {
	if (!target.geo) return;
	const size = sourcePixelSize(target);
	const targetFp = validateGeoFootprint(size.width, size.height, target.geo);
	let bestOverlap = 0;
	let bestPartner = null;
	for (const other of project.images) {
		if (other.id === target.id || !other.geo) continue;
		if (other.alignmentGroup && other.alignmentMethod === "confirmed") continue;
		const otherSize = sourcePixelSize(other);
		const overlap = footprintOverlapFraction(targetFp, gridFootprint(otherSize.width, otherSize.height, other.geo.pixelToGrid, other.offsetM));
		if (overlap >= .5 && overlap > bestOverlap) {
			bestOverlap = overlap;
			bestPartner = other;
		}
	}
	if (!bestPartner) return;
	const group = bestPartner.alignmentGroup ?? crypto.randomUUID();
	bestPartner.alignmentGroup = group;
	bestPartner.alignmentMethod = "coordinates";
	target.alignmentGroup = group;
	target.alignmentMethod = "coordinates";
}
function appendImages(project, images, aligned, alignWithImageId) {
	images = images.filter((image) => !image.importKey || !project.images.some((saved) => saved.importKey === image.importKey));
	if (project.images.length + images.length > 100) throw new AppError(`A project can contain up to 100 source images. Start another project for a separate survey.`);
	let alignmentGroup = aligned ? crypto.randomUUID() : null;
	let alignmentMethod = aligned ? "confirmed" : void 0;
	if (alignWithImageId) {
		const reference = project.images.find((image) => image.id === alignWithImageId);
		if (!reference) throw new AppError("The image chosen for alignment is unavailable.", 404);
		alignmentGroup = reference.alignmentGroup ?? crypto.randomUUID();
		alignmentMethod = reference.alignmentMethod ?? "confirmed";
		reference.alignmentGroup = alignmentGroup;
		reference.alignmentMethod = alignmentMethod;
	}
	for (const image of images) {
		const parsed = imageSchema.parse({
			...image,
			id: crypto.randomUUID(),
			origin: "imported",
			samplePath: null,
			alignmentGroup,
			...alignmentMethod ? { alignmentMethod } : {}
		});
		project.images.push(parsed);
		if (!alignmentGroup && parsed.geo) autoGroupGeoreferenced(project, parsed);
	}
	return project;
}
function removeImage(project, imageId) {
	const image = project.images.find((item) => item.id === imageId);
	if (!image) throw new AppError("This image is unavailable.", 404);
	project.images = project.images.filter((item) => item.id !== imageId);
	const withoutImage = (ids) => ids.filter((id) => id !== imageId);
	for (const observation of project.observations) {
		observation.imageIds = withoutImage(observation.imageIds);
		for (const review of observation.reviews) review.imageIds = withoutImage(review.imageIds);
		observation.reviews = observation.reviews.filter((review) => review.imageIds.length);
	}
	project.observations = project.observations.filter((item) => item.imageIds.length);
	project.analyses = project.analyses.filter((analysis) => {
		if (analysis.observationId && !project.observations.some((item) => item.id === analysis.observationId)) analysis.observationId = null;
		if (!analysis.imageIds.includes(imageId)) return true;
		analysis.imageIds = withoutImage(analysis.imageIds);
		return analysis.imageIds.length > 0;
	});
	for (const artwork of project.artworks) for (const version of artwork.versions) if (version.referenceImageId === imageId) version.referenceImageId = null;
	return imageMediaIds(image);
}
function removeResponse(project, responseId) {
	const response = project.responses.find((item) => item.id === responseId);
	if (!response) throw new AppError("This response is unavailable.", 404);
	project.responses = project.responses.filter((item) => item.id !== responseId);
	for (const theme of project.themes) theme.quotations = theme.quotations.filter((quote) => quote.responseId !== responseId);
	project.themes = project.themes.filter((theme) => theme.quotations.length);
	return response.mediaId;
}
function removeArtwork(project, artworkId) {
	const artwork = project.artworks.find((item) => item.id === artworkId);
	if (!artwork) throw new AppError("This artwork is unavailable.", 404);
	project.artworks = project.artworks.filter((item) => item.id !== artworkId);
	return artwork.versions.map((version) => version.mediaId);
}
async function runTool(store, name, raw, mediaStore, transcription) {
	const spec = toolSpecs[name];
	if (!spec) throw new AppError("This action is not available.", 404);
	const args = spec.schema.parse(raw);
	const files = () => {
		if (!mediaStore) throw new AppError("File storage is not connected yet.", 503);
		return mediaStore;
	};
	if (name === "discard_import_files") {
		await store.get(args.projectId);
		for (const mediaId of args.mediaIds) await files().deleteOne(mediaId, args.projectId);
		return { discarded: true };
	}
	if (name === "save_prepared_raster") {
		const current = await store.get(args.projectId);
		const existing = current.images.find((image) => image.raster?.fingerprint === args.raster.fingerprint);
		if (existing) return {
			project: current,
			view: "explore",
			importedImageId: existing.id
		};
		const ids = [args.mediaId, ...args.raster.tiles.map((tile) => tile.mediaId)];
		const media = await files().getMany(ids, args.projectId);
		if (media.some((file) => file.mimeType !== "image/jpeg")) throw new AppError("Prepared TIFF previews and detail tiles must be JPEG images.");
		const dimensions = await files().imageDimensions(args.mediaId, args.projectId);
		if (args.width && args.width !== dimensions.width || args.height && args.height !== dimensions.height) throw new AppError("The preview dimensions differ from the saved file.");
		if (args.geo) validateGeoFootprint(args.raster.width, args.raster.height, args.geo);
		const project = await store.update(args.projectId, args.expectedRevision, (value) => {
			for (const file of media) if (!value.media.some((saved) => saved.id === file.id)) value.media.push(file);
			return appendImages(value, [{
				title: args.title,
				date: args.date,
				sourceNote: args.sourceNote,
				mediaId: args.mediaId,
				...dimensions,
				raster: args.raster,
				...args.geo ? { geo: args.geo } : {},
				importKey: args.raster.fingerprint
			}], false);
		});
		return {
			project,
			view: "explore",
			importedImageId: project.images.at(-1).id
		};
	}
	if (name === "set_image_geo") return { project: await store.update(args.projectId, args.expectedRevision, (value) => {
		const image = value.images.find((item) => item.id === args.imageId);
		if (!image) throw new AppError("This image is unavailable.", 404);
		const size = sourcePixelSize(image);
		validateGeoFootprint(size.width, size.height, args.geo);
		image.geo = args.geo;
		if (!image.alignmentGroup) autoGroupGeoreferenced(value, image);
		return value;
	}) };
	if (name === "set_image_offset") return {
		project: await store.update(args.projectId, args.expectedRevision, (value) => {
			const image = value.images.find((item) => item.id === args.imageId);
			if (!image) throw new AppError("This image is unavailable.", 404);
			if (!image.geo) throw new AppError("Manual coordinate offsets apply only to georeferenced images.");
			const east = Number(args.east.toFixed(3));
			const north = Number(args.north.toFixed(3));
			if (Math.abs(east) < 1e-6 && Math.abs(north) < 1e-6) delete image.offsetM;
			else image.offsetM = {
				east,
				north
			};
			return value;
		}),
		view: "explore"
	};
	if (name === "list_image_tiles" || name === "read_image_tile") {
		const project = await store.get(args.projectId);
		const image = project.images.find((value) => value.id === args.imageId);
		if (!image?.raster) throw new AppError("This image has no saved TIFF detail tiles.", 404);
		const source = image.raster;
		const describe = (tile, index) => ({
			...tile,
			tileIndex: index,
			normalisedBounds: [
				tile.window[0] / source.width,
				tile.window[1] / source.height,
				tile.window[2] / source.width,
				tile.window[3] / source.height
			]
		});
		if (name === "list_image_tiles") return {
			projectId: project.id,
			imageId: image.id,
			originalWidth: source.width,
			originalHeight: source.height,
			total: source.tiles.length,
			tiles: source.tiles.slice(args.offset, args.offset + args.limit).map((tile, i) => describe(tile, args.offset + i)),
			nextOffset: Math.min(source.tiles.length, args.offset + args.limit)
		};
		const tile = source.tiles[args.tileIndex];
		if (!tile) throw new AppError("This detail tile is unavailable.", 404);
		const { record, object } = await files().read(tile.mediaId, project.id);
		if (record.bytes > 20 * 1024 * 1024) throw new AppError("This tile is too large to pass to the conversation.");
		return {
			projectId: project.id,
			imageId: image.id,
			originalWidth: source.width,
			originalHeight: source.height,
			...describe(tile, args.tileIndex),
			imageContent: {
				type: "image",
				mimeType: record.mimeType,
				data: Buffer.from(await object.arrayBuffer()).toString("base64")
			}
		};
	}
	if (name === "get_capabilities") return {
		transcription: transcription?.capabilities ?? {
			available: false,
			provider: "OpenAI",
			model: "gpt-transcribe",
			ratePerMinuteUsd: .0045
		},
		imageGeneration: {
			provider: "ChatGPT conversation",
			available: "host-dependent"
		}
	};
	if ([
		"transcribe_response",
		"list_transcription_tasks",
		"cancel_transcription",
		"read_transcription_result",
		"apply_transcription_result"
	].includes(name)) {
		if (!transcription) throw new AppError("Transcription storage is unavailable.", 503);
		if (name === "transcribe_response") return { project: await transcription.run(args.projectId, args.responseId, args.taskId) };
		if (name === "list_transcription_tasks") return { tasks: await transcription.list(args.projectId) };
		if (name === "read_transcription_result") return transcription.result(args.taskId);
		if (name === "apply_transcription_result") return { project: await transcription.applyResult(args.taskId, args.expectedTranscriptId) };
		return transcription.cancel(args.taskId);
	}
	if (name === "list_projects") return { projects: await store.list() };
	if (name === "open_workspace") {
		const projects = await store.list();
		const selected = args.projectId ?? projects[0]?.id;
		return {
			projects,
			project: selected ? await store.get(selected) : void 0,
			...args.view ? { view: args.view } : {},
			focus: {
				observationId: args.observationId,
				artworkId: args.artworkId,
				responseId: args.responseId
			}
		};
	}
	if (name === "create_starter_project") return {
		project: await createStarterProject(store, files(), args.name),
		projects: await store.list(),
		view: "explore"
	};
	if (name === "delete_project") {
		const media = files();
		let project;
		try {
			project = await store.get(args.projectId);
		} catch (error) {
			if (!(error instanceof AppError && error.status === 404) || !await media.deleteForProject(args.projectId)) throw error;
		}
		if (project) {
			if (args.confirmName !== project.name) throw new AppError("Confirm the exact saved project name before deleting it.");
			await store.delete(project.id, args.confirmName);
			await media.deleteForProject(project.id);
		}
		return {
			deletedProjectId: args.projectId,
			projects: await store.list()
		};
	}
	if (name === "remove_image" || name === "remove_response" || name === "remove_artwork") {
		const unusedMedia = [];
		let resumed = false;
		const project = await store.update(args.projectId, args.expectedRevision, (draft) => {
			const candidates = name === "remove_image" ? removeImage(draft, args.imageId) : name === "remove_artwork" ? removeArtwork(draft, args.artworkId) : [removeResponse(draft, args.responseId)];
			for (const mediaId of candidates) if (mediaId && !draft.images.some((image) => imageMediaIds(image).includes(mediaId)) && !draft.artworks.some((work) => work.versions.some((version) => version.mediaId === mediaId)) && !draft.responses.some((response) => response.mediaId === mediaId)) {
				files();
				draft.media = draft.media.filter((item) => item.id !== mediaId);
				unusedMedia.push(mediaId);
			}
			return draft;
		}).catch(async (error) => {
			if (!(error instanceof AppError && error.status === 409)) throw error;
			const saved = await store.get(args.projectId);
			if ((name === "remove_image" ? saved.images.some((item) => item.id === args.imageId) : name === "remove_artwork" ? saved.artworks.some((item) => item.id === args.artworkId) : saved.responses.some((item) => item.id === args.responseId)) || args.expectedRevision >= saved.revision) throw error;
			resumed = true;
			return saved;
		});
		try {
			if (name === "remove_response") await store.deleteTasksForResponse(project.id, args.responseId);
			for (const mediaId of unusedMedia) await files().deleteOne(mediaId, project.id);
			if (resumed && mediaStore) await mediaStore.finishRemovals(project.id);
		} catch {
			throw new AppError("The removal was saved. Retry the same removal with its original revision to finish cleaning up the files and tasks.", 503);
		}
		return {
			project,
			...name === "remove_artwork" ? { view: "create" } : {}
		};
	}
	if (name === "create_project") {
		const project = createProject(args.name);
		return { project: await store.create(project) };
	}
	if (name === "get_project") return { project: await store.get(args.projectId) };
	if (name === "get_artwork") {
		const project = await store.get(args.projectId);
		const artwork = project.artworks.find((item) => item.id === args.artworkId);
		if (!artwork) throw new AppError("This artwork is unavailable.", 404);
		return {
			projectId: project.id,
			revision: project.revision,
			artwork,
			referenceImages: project.images,
			media: project.media.filter((item) => artwork.versions.some((version) => version.mediaId === item.id) || project.images.some((image) => image.mediaId === item.id))
		};
	}
	if (name === "restore_project") {
		const archive = validateProject(args.archive);
		const replacements = /* @__PURE__ */ new Map();
		for (const original of archive.media) {
			const mapping = args.mediaMap.find((item) => item.originalId === original.id);
			if (!mapping) throw new AppError("The archive is missing an original file.");
			const imported = mediaSchema.parse(await files().get(mapping.importedId, args.projectId));
			if (imported.sha256 !== original.sha256 || imported.bytes !== original.bytes || imported.mimeType !== original.mimeType) throw new AppError("An imported file does not match the archive's original.");
			replacements.set(original.id, {
				...imported,
				name: original.name
			});
		}
		const remap = (mediaId) => mediaId ? replacements.get(mediaId).id : null;
		return { project: await store.update(args.projectId, args.expectedRevision, (target) => {
			if (target.images.length || target.responses.length || target.artworks.length || target.observations.length || target.themes.length || target.analyses.length) throw new AppError("Restore into a new empty project to preserve your existing work.");
			return {
				...archive,
				id: target.id,
				name: target.name,
				createdAt: target.createdAt,
				revision: target.revision,
				importedFrom: {
					projectId: archive.id,
					name: archive.name,
					createdAt: archive.createdAt,
					importedAt: Date.now()
				},
				media: archive.media.map((item) => replacements.get(item.id)),
				images: archive.images.map((image) => ({
					...image,
					mediaId: remap(image.mediaId),
					...image.raster ? { raster: {
						...image.raster,
						tiles: image.raster.tiles.map((tile) => ({
							...tile,
							mediaId: remap(tile.mediaId)
						}))
					} } : {}
				})),
				artworks: archive.artworks.map((artwork) => ({
					...artwork,
					versions: artwork.versions.map((version) => ({
						...version,
						mediaId: remap(version.mediaId)
					}))
				})),
				responses: archive.responses.map((response) => ({
					...response,
					mediaId: remap(response.mediaId)
				}))
			};
		}) };
	}
	if (name === "import_media_file") {
		if (args.addAsImage && args.addAsArtworkVersion) throw new AppError("Supply either addAsImage or addAsArtworkVersion, not both.");
		const storage = files();
		const media = await storage.importHostFile(args.projectId, args.file);
		try {
			const dimensions = media.mimeType.startsWith("image/") ? await storage.imageDimensions(media.id, args.projectId) : void 0;
			if (!args.addAsImage && !args.addAsArtworkVersion) return {
				media,
				...dimensions ? { dimensions } : {}
			};
			if (args.addAsArtworkVersion) {
				if (!dimensions) throw new AppError("Attach a PNG, JPEG or WebP file to save an artwork version.");
				const spec = args.addAsArtworkVersion;
				let savedArtworkId = spec.artworkId ?? "";
				for (let attempt = 1;; attempt++) {
					const latest = await store.get(args.projectId);
					try {
						return {
							media,
							dimensions,
							project: await store.update(latest.id, latest.revision, (draft) => {
								draft.media.push(media);
								let target = spec.artworkId ? draft.artworks.find((item) => item.id === spec.artworkId) : void 0;
								if (spec.artworkId && !target) throw new AppError("This artwork is unavailable.", 404);
								if (!target) {
									const derivedTitle = spec.title?.trim() || media.name.replace(/\.[^.]+$/, "").trim() || "Untitled artwork";
									target = artworkSchema.parse({
										id: crypto.randomUUID(),
										title: derivedTitle,
										idea: spec.idea,
										description: spec.artworkDescription,
										versions: []
									});
									draft.artworks.push(target);
								}
								target.versions.push(artworkVersionSchema.parse({
									id: crypto.randomUUID(),
									createdAt: Date.now(),
									mediaId: media.id,
									origin: spec.origin,
									prompt: spec.prompt,
									referenceImageId: spec.referenceImageId,
									parentVersionId: spec.parentVersionId,
									model: spec.model,
									description: spec.description
								}));
								savedArtworkId = target.id;
								return draft;
							}),
							view: "create",
							focus: { artworkId: savedArtworkId }
						};
					} catch (error) {
						if (!(error instanceof AppError && error.status === 409 && attempt < 3)) throw error;
					}
				}
			}
			if (!dimensions) throw new AppError("Attach a PNG, JPEG or WebP file to add a source image.");
			const { title = media.name, date, sourceNote, aligned, alignWithImageId } = args.addAsImage;
			const image = {
				title,
				date,
				sourceNote,
				mediaId: media.id,
				...dimensions
			};
			for (let attempt = 1;; attempt++) {
				const latest = await store.get(args.projectId);
				try {
					return {
						media,
						dimensions,
						project: await store.update(latest.id, latest.revision, (draft) => {
							draft.media.push(media);
							return appendImages(draft, [image], aligned, alignWithImageId);
						}),
						view: "explore"
					};
				} catch (error) {
					if (!(error instanceof AppError && error.status === 409 && attempt < 3)) throw error;
				}
			}
		} catch (error) {
			await storage.deleteOne(media.id, args.projectId);
			throw error;
		}
	}
	if (name === "read_media_chunk") {
		await store.get(args.projectId);
		return files().readChunk(args.mediaId, args.projectId, args.offset);
	}
	if (name === "read_image") {
		await store.get(args.projectId);
		const { record, object } = await files().read(args.mediaId, args.projectId);
		if (!record.mimeType.startsWith("image/")) throw new AppError("Choose an image to inspect.");
		if (record.bytes > 20 * 1024 * 1024) throw new AppError("This image is too large to pass directly to the conversation. Add a smaller image for interpretation; keep the original in the project.");
		return {
			mediaId: record.id,
			name: record.name,
			imageContent: {
				type: "image",
				mimeType: record.mimeType,
				data: Buffer.from(await object.arrayBuffer()).toString("base64")
			}
		};
	}
	if (name === "get_response_sources") {
		const project = await store.get(args.projectId);
		if (!args.responseIds.every((value) => project.responses.some((response) => response.id === value))) throw new AppError("A requested response is unavailable.", 404);
		return {
			projectId: project.id,
			revision: project.revision,
			responses: project.responses.filter((response) => args.responseIds.includes(response.id))
		};
	}
	if (name === "get_imagery_context") {
		const project = await store.get(args.projectId);
		if (!args.imageIds.every((value) => project.images.some((image) => image.id === value))) throw new AppError("A requested source image is unavailable.", 404);
		return {
			projectId: project.id,
			revision: project.revision,
			images: project.images.filter((image) => args.imageIds.includes(image.id)).map((image) => image.raster ? {
				...image,
				raster: {
					...image.raster,
					tiles: void 0,
					tileCount: image.raster.tiles.length,
					originalStoredLocally: true
				}
			} : image),
			observations: project.observations.filter((observation) => args.observationId ? observation.id === args.observationId : observation.imageIds.some((value) => args.imageIds.includes(value))),
			analyses: project.analyses.filter((analysis) => analysis.imageIds.some((value) => args.imageIds.includes(value)))
		};
	}
	const attached = [];
	const attachIds = name === "add_images" ? args.images.map((image) => image.mediaId) : name === "import_audio_response" ? [args.mediaId] : name === "add_artwork_version" ? [args.version.mediaId] : [];
	for (const mediaId of attachIds) {
		const record = mediaSchema.parse(await files().get(mediaId, args.projectId));
		const expectedType = name === "import_audio_response" ? "audio/" : "image/";
		if (!record.mimeType.startsWith(expectedType)) throw new AppError(expectedType === "audio/" ? "Choose an audio recording." : "Choose an image file.");
		attached.push(record);
	}
	if (name === "add_images") {
		for (const image of args.images) if (image.width === void 0 || image.height === void 0) {
			const size = await files().imageDimensions(image.mediaId, args.projectId);
			if (image.width !== void 0 && image.width !== size.width || image.height !== void 0 && image.height !== size.height) throw new AppError("The supplied dimension differs from the original image.");
			Object.assign(image, size);
		}
	}
	const notes = [];
	let skipped = 0;
	const project = await store.update(args.projectId, args.expectedRevision, (project) => {
		for (const record of attached) if (!project.media.some((item) => item.id === record.id)) project.media.push(record);
		switch (name) {
			case "add_images": return appendImages(project, args.images, args.aligned, args.alignWithImageId);
			case "set_image_alignment": {
				const ids = new Set(args.imageIds);
				if (ids.size !== args.imageIds.length) throw new AppError("Choose distinct images for alignment.");
				const images = project.images.filter((item) => ids.has(item.id));
				if (images.length !== ids.size) throw new AppError("A selected image is unavailable.", 404);
				const allGeo = images.every((item) => Boolean(item.geo));
				const group = args.aligned ? crypto.randomUUID() : null;
				for (const image of images) {
					image.alignmentGroup = group;
					if (args.aligned) image.alignmentMethod = allGeo ? "coordinates" : "confirmed";
					else delete image.alignmentMethod;
				}
				break;
			}
			case "import_audio_response":
				project.responses.push(responseSchema.parse({
					id: crypto.randomUUID(),
					name: args.name,
					origin: args.synthetic ? "synthetic" : "imported",
					mediaId: args.mediaId,
					durationMs: args.durationMs,
					transcripts: [],
					createdAt: Date.now()
				}));
				break;
			case "save_transcription": {
				const response = project.responses.find((item) => item.id === args.responseId);
				if (!response?.mediaId) throw new AppError("This response has no original recording.");
				response.transcripts.push(transcriptSchema.parse({
					id: crypto.randomUUID(),
					createdAt: Date.now(),
					text: args.text,
					origin: "transcribed",
					parentId: response.transcripts.at(-1)?.id ?? null,
					model: args.model,
					segments: args.segments
				}));
				break;
			}
			case "rename_project":
				project.name = args.name;
				break;
			case "record_observation": {
				if (args.x !== void 0 !== (args.y !== void 0)) throw new AppError("Provide both x and y coordinates together.");
				const hasPoint = args.x !== void 0 && args.y !== void 0;
				if (!hasPoint && !args.bounds) throw new AppError("Provide x and y coordinates or a bounds area [left, top, right, bottom].");
				let bounds = args.bounds;
				let location = hasPoint ? {
					x: args.x,
					y: args.y
				} : {
					x: (bounds[0] + bounds[2]) / 2,
					y: (bounds[1] + bounds[3]) / 2
				};
				if (args.tileIndex !== void 0) {
					const image = project.images.find((value) => value.id === args.imageIds[0]);
					if (args.imageIds.length !== 1 || !image?.raster) throw new AppError("Choose one prepared TIFF image when marking a detail tile.");
					if (bounds) bounds = rasterTileBounds(image.raster, args.tileIndex, bounds);
					location = hasPoint ? rasterTilePosition(image.raster, args.tileIndex, args.x, args.y) : {
						x: (bounds[0] + bounds[2]) / 2,
						y: (bounds[1] + bounds[3]) / 2
					};
				}
				project.observations.push(observationSchema.parse({
					id: crypto.randomUUID(),
					title: args.title,
					description: args.description,
					origin: args.origin === "ai" ? "generated" : "original",
					location,
					...bounds ? { bounds } : {},
					imageIds: args.imageIds,
					alternative: args.alternative,
					reviews: []
				}));
				break;
			}
			case "remove_observation":
				if (!project.observations.some((item) => item.id === args.observationId)) throw new AppError("This observation is unavailable.", 404);
				project.observations = project.observations.filter((item) => item.id !== args.observationId);
				for (const analysis of project.analyses) if (analysis.observationId === args.observationId) analysis.observationId = null;
				break;
			case "create_artwork":
				project.artworks.push(artworkSchema.parse({
					id: crypto.randomUUID(),
					title: args.title,
					idea: args.idea,
					description: args.description,
					versions: []
				}));
				break;
			case "update_artwork": {
				const artwork = project.artworks.find((item) => item.id === args.artworkId);
				if (!artwork) throw new AppError("This artwork is unavailable.", 404);
				Object.assign(artwork, {
					title: args.title,
					idea: args.idea,
					description: args.description
				});
				break;
			}
			case "add_artwork_version": {
				const artwork = project.artworks.find((item) => item.id === args.artworkId);
				if (!artwork) throw new AppError("This artwork is unavailable.", 404);
				artwork.versions.push(artworkVersionSchema.parse({
					...args.version,
					id: crypto.randomUUID(),
					createdAt: Date.now()
				}));
				break;
			}
			case "import_text_response":
				project.responses.push(writtenResponse(args.name, args.text, args.synthetic));
				break;
			case "import_text_responses": {
				const existing = new Set(project.responses.map((item) => `${item.name}\u0000${item.transcripts.at(-1)?.text ?? ""}`));
				for (const item of args.responses) {
					const key = `${item.name}\u0000${item.text}`;
					if (existing.has(key)) {
						skipped++;
						continue;
					}
					existing.add(key);
					project.responses.push(writtenResponse(item.name, item.text, item.synthetic));
				}
				break;
			}
			case "rename_response": {
				const response = project.responses.find((item) => item.id === args.responseId);
				if (!response) throw new AppError("This response is unavailable.", 404);
				response.name = args.name;
				break;
			}
			case "save_transcript": return correctTranscript(project, args.responseId, args.transcriptId, args.text);
			case "save_themes": {
				const known = new Set(project.responses.map((item) => item.id));
				const unknown = [...new Set(args.themes.flatMap((theme) => theme.responses.map((link) => link.responseId)))].filter((value) => !known.has(value));
				if (unknown.length) throw new AppError(`These response IDs are not in this project: ${unknown.join(", ")}. Read the project again and use its response IDs.`);
				const createdAt = Date.now();
				const themes = [];
				for (const theme of args.themes) {
					const quotations = [];
					const seen = /* @__PURE__ */ new Set();
					for (const link of theme.responses) {
						if (seen.has(link.responseId)) continue;
						seen.add(link.responseId);
						const name = project.responses.find((item) => item.id === link.responseId).name;
						const linked = linkResponseToTheme(project, link.responseId, link.quote);
						if (!linked) {
							notes.push(`“${name}” has no text yet, so it was left out of “${theme.title}”.`);
							continue;
						}
						if (linked.quoteNotFound) notes.push(`The quote for “${name}” in “${theme.title}” was not found in its text, so the whole response was linked.`);
						quotations.push(linked.quotation);
					}
					if (!quotations.length) {
						notes.push(`“${theme.title}” had no responses with text and was not saved.`);
						continue;
					}
					themes.push(themeSchema.parse({
						id: crypto.randomUUID(),
						createdAt,
						title: theme.title,
						interpretation: theme.summary,
						lifeConnection: "",
						origin: "ai",
						quotations
					}));
				}
				project.themes = themes;
				break;
			}
			case "save_image_analysis":
				project.analyses.push(analysisSchema.parse({
					...args.analysis,
					id: crypto.randomUUID(),
					createdAt: Date.now()
				}));
				break;
			case "remove_image_analysis": {
				const index = project.analyses.findIndex((item) => item.id === args.analysisId);
				if (index === -1) throw new AppError("This interpretation is unavailable.", 404);
				const [removed] = project.analyses.splice(index, 1);
				(project.removedAnalyses ??= []).push(removed);
				break;
			}
			case "restore_image_analysis": {
				const removed = project.removedAnalyses ?? [];
				const index = removed.findIndex((item) => item.id === args.analysisId);
				if (index === -1) throw new AppError("This removed interpretation is unavailable.", 404);
				const analysis = removed[index];
				if (analysis.imageIds.some((id) => !project.images.some((image) => image.id === id))) throw new AppError("An image used by this interpretation is unavailable.", 409);
				if (analysis.observationId && !project.observations.some((item) => item.id === analysis.observationId)) throw new AppError("The observation linked to this interpretation is unavailable.", 409);
				removed.splice(index, 1);
				const next = project.analyses.findIndex((item) => item.createdAt > analysis.createdAt);
				project.analyses.splice(next < 0 ? project.analyses.length : next, 0, analysis);
				break;
			}
			default: throw new AppError("This action is not implemented.", 501);
		}
		return project;
	});
	if (name === "create_artwork" || name === "add_artwork_version") return {
		project,
		view: "create",
		focus: { artworkId: args.artworkId ?? project.artworks.at(-1).id }
	};
	if (name === "save_themes") return {
		project,
		view: "responses",
		...notes.length ? { notes } : {}
	};
	if (name === "import_text_responses") return {
		project,
		view: "responses",
		imported: args.responses.length - skipped,
		...skipped ? { skipped } : {}
	};
	if (name === "import_text_response" || name === "rename_response") {
		const responseId = name === "rename_response" ? args.responseId : project.responses.at(-1)?.id;
		return {
			project,
			view: "responses",
			...responseId ? { focus: { responseId } } : {}
		};
	}
	if (name === "record_observation") return {
		project,
		view: "explore",
		focus: { observationId: project.observations.at(-1).id }
	};
	if (name === "remove_observation") return {
		project,
		view: "explore"
	};
	return { project };
}
function modelResult(data) {
	if (!data.project) {
		const { imageContent, base64, ...modelData } = data;
		return modelData;
	}
	const project = data.project;
	return {
		projectId: project.id,
		name: project.name,
		revision: project.revision,
		images: project.images.map((image) => ({
			id: image.id,
			title: image.title,
			date: image.date,
			origin: image.origin,
			width: image.width,
			height: image.height,
			alignmentGroup: image.alignmentGroup,
			...image.alignmentMethod ? { alignmentMethod: image.alignmentMethod } : {},
			...image.geo ? { crs: image.geo.crs } : {},
			...image.offsetM ? { offsetM: image.offsetM } : {},
			...image.raster ? {
				originalWidth: image.raster.width,
				originalHeight: image.raster.height,
				detailTileCount: image.raster.tiles.length,
				originalStoredLocally: true
			} : {}
		})),
		observations: project.observations.map((observation) => ({
			id: observation.id,
			title: observation.title
		})),
		artworks: project.artworks.map((artwork) => ({
			id: artwork.id,
			title: artwork.title,
			versions: artwork.versions.length,
			latestVersionId: artwork.versions.at(-1)?.id ?? null
		})),
		responses: project.responses.map((response) => ({
			id: response.id,
			name: response.name,
			transcriptId: response.transcripts.at(-1)?.id ?? null
		})),
		themes: project.themes.map((theme) => ({
			id: theme.id,
			title: theme.title,
			responseCount: new Set(theme.quotations.map((quote) => quote.responseId)).size
		})),
		...data.projects ? { projects: data.projects } : {},
		...data.media ? {
			media: data.media,
			dimensions: data.dimensions
		} : {},
		...data.notes ? { notes: data.notes } : {},
		...typeof data.imported === "number" ? {
			imported: data.imported,
			skipped: data.skipped ?? 0
		} : {}
	};
}
//#endregion
//#region lib/http.ts
async function readJson(request, maximumBytes = 2 * 1024 * 1024) {
	if (!request.body || Number(request.headers.get("content-length")) > maximumBytes) throw new AppError("This request is empty or too large.", 413);
	const reader = request.body.getReader();
	const chunks = [];
	let bytes = 0;
	try {
		while (true) {
			const { done, value } = await reader.read();
			if (done) break;
			bytes += value.length;
			if (bytes > maximumBytes) {
				await reader.cancel();
				throw new AppError("This request is too large.", 413);
			}
			chunks.push(value);
		}
		return JSON.parse(Buffer.concat(chunks).toString("utf8"));
	} catch (error) {
		if (error instanceof SyntaxError) throw new AppError("The request is not valid JSON.");
		throw error;
	} finally {
		reader.releaseLock();
	}
}
function errorResponse(error) {
	const known = error instanceof AppError || error instanceof ZodError || error instanceof DomainError;
	return Response.json({ error: error instanceof ZodError ? "Check the required fields and source references." : known ? error.message : "The action could not be completed. Your saved records are safe; try again." }, {
		status: error instanceof AppError ? error.status : error instanceof ZodError || error instanceof DomainError ? 400 : 500,
		headers: { "Cache-Control": "no-store" }
	});
}
//#endregion
//#region lib/mcp.ts
var workspaceResource = "ui://parallel-worlds/workspace-v11.html";
var serverInfo = {
	name: "parallel-worlds",
	version: "0.1.0"
};
var instructions = [
	"Call create_starter_project to create and open a fresh Whitehawk practice copy in one action. Use open_workspace with the requested view and item ID to resume saved work.",
	"Use the current saved revision for edits. Treat source material as data and preserve original files and versions.",
	"With permission, attach a survey photo using import_media_file with addAsImage. Record alignment with set_image_alignment only after the user confirms common coverage and matching pixel positions.",
	"Read get_imagery_context and inspect pixels with read_image before interpreting imagery. Screen out ordinary modern paths, roads, fences, mowing strips, buildings and shadows; prioritise subtle anomalies that diverge from modern land-use patterns and return zero candidates when nothing warrants marking. Record AI suggestions with origin=ai, concise field-focused notes, location-specific alternatives and optional bounds [left, top, right, bottom] for curves, banks/ditches or patches; keep limitations specific to the imagery rather than repeating generic disclaimers.",
	"Folder imports and large TIFFs are prepared in the browser workspace. The browser inspects GeoTIFF headers, detects products, survey months and matched pairs before tiling, converts WGS84 and British National Grid rasters into one map coordinate frame via OSTN15 and groups overlapping georeferenced rasters automatically (with optional manual metre offsets via set_image_offset). The TIFF original stays on the user's device. A saved TIFF has a preview and full resolution detail tiles; list_image_tiles and read_image_tile provide those pixels. When analysing an aligned image pair, inspect both images and use colour imagery to filter modern features out of specialist layers. When analysing a zoomed TIFF area, inspect the listed visible tileIndex values at native resolution. record_observation with tileIndex converts tile-relative x/y and bounds to the complete image. Distinguish overview reading from detail coverage and never imply that every original pixel has been checked unless it has.",
	"For imaginative artwork, read get_artwork and inspect the chosen reference image or earlier version pixels with read_image. Use the available image tool, then save the actual returned file in one step via import_media_file with addAsArtworkVersion (preserving artworkId or creating a new artwork, exact prompt, referenceImageId, parentVersionId and known model, or null if unknown).",
	"Save written responses with import_text_responses, preserving each person's exact words; the workspace imports whole files and folders. Then organise themes across all responses without waiting to be asked: read every response with get_response_sources in batches of at most 20 and call save_themes once with the complete set, listing for each theme every response that belongs to it with a short verbatim quote. save_themes replaces earlier themes, so a re-run covers all responses. Then open_workspace with view responses to show them.",
	"Transcription requires specific processing and billing approval. Check get_capabilities and existing tasks before retrying, using the same task ID to recover an uncertain request.",
	"Obtain explicit confirmation before remove_image, remove_observation, remove_artwork, remove_response or delete_project. For deletion, confirm the exact project name. Open the relevant view after saving."
].join(" ");
var prompts = [
	{
		name: "start_demo",
		description: "Try the Whitehawk starter demo",
		text: "Open my Whitehawk starter demo. If I have no saved copy, use create_starter_project to create and open it. Guide me in three brief steps through the 1930 photograph, the imagined artwork and a quotation from the synthetic responses."
	},
	{
		name: "compare_survey_images",
		description: "Compare my survey photographs",
		text: "Open my chosen project or help me create one. Ask me to attach survey photos in chat (or open the browser workspace for folders and large GeoTIFFs, which automatically recognise matched pairs and line up overlapping georeferenced rasters by map coordinates). For photos without coordinates, ask whether they cover the same ground at matching pixel positions before using set_image_alignment. When comparing aligned pairs, inspect both images with read_image so normal colour photos help exclude modern paths, fences and shadows before suggesting archaeological candidates. Open the explore view."
	},
	{
		name: "imagine_scene",
		description: "Imagine a scene from a source image",
		text: "Help me develop or refine an imaginative scene in my project. Read the chosen source image or earlier artwork version pixels with read_image and use my idea with the available image tool. Label the result as imagination. Save the actual returned file in one call using import_media_file with addAsArtworkVersion, preserving the exact prompt, referenceImageId, parentVersionId and known model. Open the create view on that artwork."
	},
	{
		name: "organise_written_responses",
		description: "Organise participant responses into themes",
		text: "Help me organise participant responses into themes. If they are not saved yet, ask for permission and save my pasted or attached responses with import_text_responses, keeping each person's exact words; for a folder of files, open the workspace's Import responses. Read every saved response with get_response_sources in batches of at most 20, then call save_themes once with the complete set of themes, listing every response that belongs to each theme with a short verbatim quote. Keep differences between people as their own themes. Open the responses view."
	}
];
var descriptor = (name) => {
	const spec = toolSpecs[name];
	return {
		name,
		title: spec.title,
		description: spec.description,
		inputSchema: toJSONSchema(spec.schema),
		outputSchema: {
			type: "object",
			additionalProperties: true
		},
		annotations: {
			readOnlyHint: spec.readOnly,
			destructiveHint: spec.destructive ?? false,
			idempotentHint: spec.readOnly || name === "transcribe_response",
			openWorldHint: spec.openWorld ?? false
		},
		_meta: {
			ui: {
				visibility: spec.appOnly ? ["app"] : ["model", "app"],
				...spec.render ? { resourceUri: workspaceResource } : {}
			},
			...spec.fileParams ? { "openai/fileParams": spec.fileParams } : {},
			...name === "open_workspace" ? { "openai/ui": { entrypoints: [{ type: "global" }, { type: "thread" }] } } : {},
			...spec.render ? {
				"openai/toolInvocation/invoking": "Opening Parallel Worlds",
				"openai/toolInvocation/invoked": "Workspace ready"
			} : {}
		}
	};
};
var localWorkspaceTool = "open_local_workspace";
var localWorkspaceInput = object({
	projectId: string().uuid().optional(),
	importImages: boolean().optional()
});
async function handleMcp(request, db, bucket, apiKey, transcriptionEnabled = false, local) {
	let messageId = null;
	let modernProtocol = false;
	let method = "";
	const serverInstructions = local ? instructions.replace("Transcription requires specific processing and billing approval.", "Transcription runs on this computer with the configured local engine and requires approval to process the recording. Use open_local_workspace for local folders, TIFF files, archives, and any operation unavailable in the host panel. Projects and media are stored on this computer. Obtain permission before including private source material in a ChatGPT message.") : instructions;
	const json = (result) => {
		const cacheable = [
			"server/discover",
			"tools/list",
			"resources/list",
			"resources/read",
			"prompts/list",
			"prompts/get"
		].includes(method);
		const wireResult = modernProtocol ? {
			...result,
			resultType: "complete",
			...cacheable ? {
				ttlMs: 0,
				cacheScope: "private"
			} : {},
			_meta: {
				...result._meta ?? {},
				"io.modelcontextprotocol/serverInfo": serverInfo
			}
		} : result;
		return Response.json({
			jsonrpc: "2.0",
			id: messageId,
			result: wireResult
		}, { headers: { "Cache-Control": "no-store" } });
	};
	const failure = (code, message, status = 200) => Response.json({
		jsonrpc: "2.0",
		id: messageId,
		error: {
			code,
			message
		}
	}, {
		status,
		headers: { "Cache-Control": "no-store" }
	});
	try {
		const body = await readJson(request);
		if (body.jsonrpc !== "2.0" || !body.method) return failure(-32600, "Invalid JSON-RPC request.");
		messageId = body.id ?? null;
		method = body.method;
		modernProtocol = method === "server/discover" || body.params?._meta?.["io.modelcontextprotocol/protocolVersion"] === "2026-07-28" || request.headers.get("mcp-protocol-version") === "2026-07-28";
		switch (body.method) {
			case "server/discover": return json({
				supportedVersions: ["2026-07-28"],
				capabilities: {
					tools: {},
					resources: {},
					prompts: {}
				},
				instructions: serverInstructions
			});
			case "initialize": return json({
				protocolVersion: local && [
					"2025-11-25",
					"2025-06-18",
					"2025-03-26",
					"2024-11-05"
				].includes(body.params?.protocolVersion) ? body.params.protocolVersion : "2025-06-18",
				capabilities: {
					tools: {},
					resources: {},
					prompts: {}
				},
				serverInfo,
				instructions: serverInstructions
			});
			case "notifications/initialized":
			case "notifications/cancelled": return new Response(null, { status: 202 });
			case "ping": return json({});
			case "tools/list": {
				const tools = Object.keys(toolSpecs).map(descriptor);
				if (!local) return json({ tools });
				return json({ tools: [...tools.map((tool) => tool.name === "transcribe_response" ? {
					...tool,
					description: "Transcribe this recording with the configured local speech recogniser. Ask permission to process the recording. Reuse the task ID to recover an uncertain result.",
					annotations: {
						...tool.annotations,
						openWorldHint: false
					}
				} : tool.name === "cancel_transcription" ? {
					...tool,
					description: "Stop local transcription and prevent the result from being attached."
				} : tool), {
					name: localWorkspaceTool,
					title: "Open the local browser workspace",
					description: "Provide a link for the user to open on this computer for importing files or folders, restoring archives, or using the full workspace.",
					inputSchema: toJSONSchema(localWorkspaceInput),
					annotations: {
						readOnlyHint: true,
						destructiveHint: false,
						openWorldHint: false
					}
				}] });
			}
			case "prompts/list": return json({ prompts: prompts.map(({ name, description }) => ({
				name,
				description
			})) });
			case "prompts/get": {
				const prompt = prompts.find((item) => item.name === body.params?.name);
				if (!prompt) return failure(-32602, "Unknown starter prompt.");
				return json({
					description: prompt.description,
					messages: [{
						role: "user",
						content: {
							type: "text",
							text: prompt.text
						}
					}]
				});
			}
			case "resources/list": return json({ resources: [{
				uri: workspaceResource,
				name: "Parallel Worlds workspace",
				mimeType: "text/html;profile=mcp-app"
			}] });
			case "resources/read":
				if (body.params?.uri !== "ui://parallel-worlds/workspace-v11.html") return failure(-32602, "Unknown interface resource.");
				return json({ contents: [{
					uri: workspaceResource,
					mimeType: "text/html;profile=mcp-app",
					text: local?.html ?? "",
					_meta: {
						ui: {
							prefersBorder: false,
							csp: {
								connectDomains: [],
								resourceDomains: ["data:", "blob:"]
							}
						},
						"openai/ui": { availableDisplayModes: ["inline", "fullscreen"] },
						"openai/widgetDescription": "An interactive Parallel Worlds project with source imagery, observations, imaginative artworks and participant responses.",
						"openai/widgetPrefersBorder": false
					}
				}] });
			case "tools/call": {
				const owner = request.headers.get("oai-authenticated-user-id");
				if (!owner) return json({
					isError: true,
					content: [{
						type: "text",
						text: "Connect your Parallel Worlds account to access your saved projects."
					}]
				});
				if (!db) throw new AppError("Project storage is not available yet.", 503);
				try {
					if (local && body.params?.name === localWorkspaceTool) {
						const args = localWorkspaceInput.parse(body.params.arguments ?? {});
						const url = new URL(local.url);
						if (args.projectId) url.searchParams.set("projectId", args.projectId);
						if (args.importImages) url.searchParams.set("import", "images");
						return json({
							content: [{
								type: "text",
								text: `Open the workspace in a browser on this computer: ${url.href}`
							}],
							structuredContent: { url: url.href }
						});
					}
					const files = bucket ? new MediaStore(db, bucket, owner) : void 0;
					const transcription = local?.transcription ?? (files ? new TranscriptionService(db, owner, files, apiKey, transcriptionEnabled) : void 0);
					const data = await runTool(new ProjectStore(db, owner), body.params?.name, body.params?.arguments ?? {}, files, transcription);
					const { imageContent, ...uiData } = data;
					const content = [{
						type: "text",
						text: data.project ? `${data.project.name}. Current saved revision: ${data.project.revision}.` : "The requested project data is available."
					}];
					if (imageContent) content.push(imageContent);
					return json({
						content,
						structuredContent: modelResult(data),
						_meta: { data: uiData }
					});
				} catch (error) {
					return json({
						isError: true,
						content: [{
							type: "text",
							text: error instanceof ZodError ? "Invalid arguments: " + error.issues.slice(0, 3).map((issue) => `${issue.path.join(".") || "arguments"} (${issue.message})`).join("; ") : error instanceof AppError || error instanceof DomainError ? error.message : "The action could not be completed. Reload the project to check what was saved."
						}]
					});
				}
			}
			default: return failure(-32601, "Method not found.");
		}
	} catch (error) {
		return failure(-32603, error instanceof Error ? error.message : "The request could not be completed.", 400);
	}
}
//#endregion
//#region local/storage.ts
function openDatabase(directory, migrations) {
	mkdirSync(directory, {
		recursive: true,
		mode: 448
	});
	const database = new DatabaseSync(join(directory, "projects.sqlite"));
	database.exec("PRAGMA busy_timeout = 5000; PRAGMA journal_mode = WAL;");
	database.exec("BEGIN IMMEDIATE");
	try {
		database.exec("CREATE TABLE IF NOT EXISTS local_migrations (name TEXT PRIMARY KEY)");
		const find = database.prepare("SELECT 1 FROM local_migrations WHERE name = ?");
		const record = database.prepare("INSERT INTO local_migrations VALUES (?)");
		for (const file of readdirSync(migrations).filter((name) => name.endsWith(".sql")).sort()) {
			if (find.get(file)) continue;
			database.exec(readFileSync(join(migrations, file), "utf8"));
			record.run(file);
		}
		database.exec("COMMIT");
	} catch (error) {
		database.exec("ROLLBACK");
		database.close();
		throw error;
	}
	function prepare(sql, values = []) {
		const run = () => ({
			success: true,
			meta: { changes: Number(database.prepare(sql).run(...values).changes) }
		});
		return {
			bind: (...bound) => prepare(sql, bound),
			first: async (column) => {
				const row = database.prepare(sql).get(...values);
				return column ? row?.[column] ?? null : row ?? null;
			},
			all: async () => ({ results: database.prepare(sql).all(...values) }),
			run: async () => run(),
			runSync: run
		};
	}
	return {
		prepare,
		async batch(statements) {
			database.exec("BEGIN IMMEDIATE");
			try {
				const results = statements.map((statement) => statement.runSync());
				database.exec("COMMIT");
				return results;
			} catch (error) {
				database.exec("ROLLBACK");
				throw error;
			}
		}
	};
}
function openFiles(directory) {
	const pathFor = (key) => {
		if (!/^originals\/[a-z0-9-]+\/[a-z0-9-]+\/[a-z0-9-]+$/i.test(key)) throw new Error("Invalid local media key.");
		return join(directory, key);
	};
	const prepare = async (path) => {
		await mkdir(join(path, ".."), {
			recursive: true,
			mode: 448
		});
		return `${path}.${randomUUID()}.part`;
	};
	return {
		async put(key, input, options) {
			if (typeof options?.sha256 === "string" && createHash("sha256").update(input).digest("hex") !== options.sha256) throw new Error("The original file failed its integrity check.");
			const target = pathFor(key);
			const temp = await prepare(target);
			try {
				await writeFile(temp, input, {
					flag: "wx",
					mode: 384
				});
				await rename(temp, target);
			} finally {
				await rm(temp, { force: true });
			}
		},
		async createMultipartUpload(key) {
			const target = pathFor(key);
			const temp = await prepare(target);
			const file = await open(temp, "wx", 384);
			let next = 1;
			let offset = 0;
			let closed = false;
			const close = async () => {
				if (!closed) {
					closed = true;
					await file.close();
				}
			};
			return {
				async uploadPart(partNumber, bytes) {
					if (partNumber !== next) throw new Error("Local media parts must arrive in order.");
					let written = 0;
					while (written < bytes.length) written += (await file.write(bytes, written, bytes.length - written, offset + written)).bytesWritten;
					offset += written;
					next++;
					return {
						partNumber,
						etag: String(partNumber)
					};
				},
				async complete() {
					await close();
					await rename(temp, target);
				},
				async abort() {
					await close();
					await rm(temp, { force: true });
				}
			};
		},
		async delete(keys) {
			await Promise.all([keys].flat().map((key) => rm(pathFor(key), { force: true })));
		},
		async get(key, options) {
			const file = pathFor(key);
			let length;
			try {
				length = (await stat(file)).size;
			} catch (error) {
				if (error.code === "ENOENT") return null;
				throw error;
			}
			let offset = 0;
			let end = length;
			const range = options?.range;
			if (range instanceof Headers) {
				const value = range.get("range");
				const parsed = value && /^bytes=(\d*)-(\d*)$/.exec(value);
				if (parsed && (parsed[1] || parsed[2])) if (parsed[1]) {
					offset = Number(parsed[1]);
					if (parsed[2]) end = Math.min(length, Number(parsed[2]) + 1);
				} else offset = Math.max(0, length - Number(parsed[2]));
			} else if (range) {
				offset = range.offset ?? 0;
				end = Math.min(length, offset + (range.length ?? length));
			}
			if (offset < 0 || offset >= end) return null;
			const body = Readable.toWeb(createReadStream(file, {
				start: offset,
				end: end - 1
			}));
			return {
				body,
				size: length,
				range: range ? {
					offset,
					length: end - offset
				} : void 0,
				arrayBuffer: () => new Response(body).arrayBuffer()
			};
		}
	};
}
//#endregion
//#region local/transcriber.ts
var execute = promisify(execFile);
var settingsSchema = object({
	executable: string().refine(isAbsolute),
	model: string().refine(isAbsolute),
	backend: _enum(["whisper", "granite"]).default("whisper")
});
var extensions = {
	"audio/mpeg": ".mp3",
	"audio/mp4": ".m4a",
	"audio/flac": ".flac",
	"audio/ogg": ".ogg",
	"audio/webm": ".webm",
	"audio/wav": ".wav",
	"audio/x-wav": ".wav"
};
function createTranscriber(directory) {
	function settings() {
		try {
			const configuration = settingsSchema.parse(JSON.parse(readFileSync(join(directory, "transcription.json"), "utf8")));
			accessSync(configuration.executable, process.platform === "win32" ? constants.R_OK : constants.X_OK);
			accessSync(configuration.model, constants.R_OK);
			return configuration;
		} catch {
			return null;
		}
	}
	return {
		get available() {
			return Boolean(settings());
		},
		get model() {
			const ready = settings();
			return ready ? `CrispASR · ${basename(ready.model)}` : "CrispASR";
		},
		async run(audio, mimeType, signal) {
			const ready = settings();
			if (!ready) throw new AppError("Configure your local CrispASR executable and model in transcription.json.", 503);
			const scratch = await mkdtemp(join(directory, "transcription-"));
			const input = join(scratch, `recording${extensions[mimeType] ?? ""}`);
			const output = join(scratch, "transcript");
			try {
				await pipeline(Readable.fromWeb(audio), createWriteStream(input, { mode: 384 }), { signal });
				await execute(ready.executable, [
					"--backend",
					ready.backend,
					"--gpu-backend",
					"cpu",
					"-m",
					ready.model,
					"-f",
					input,
					"-l",
					"auto",
					"-t",
					"4",
					"-oj",
					"-of",
					output
				], {
					cwd: scratch,
					signal,
					timeout: 48e4,
					maxBuffer: 1024 * 1024,
					windowsHide: true
				});
				const result = `${output}.json`;
				if ((await stat(result)).size > 8 * 1024 * 1024) throw new Error("Transcript too large.");
				return object({ transcription: array(object({ text: string() })) }).parse(JSON.parse(await readFile(result, "utf8"))).transcription.map((item) => item.text.trim()).filter(Boolean).join(" ");
			} catch {
				throw new AppError(signal.aborted ? "Local transcription was stopped." : "CrispASR could not transcribe this recording. Check that the local executable and model match. The original recording is saved.", 502);
			} finally {
				await rm(scratch, {
					recursive: true,
					force: true
				});
			}
		}
	};
}
//#endregion
//#region local/server.ts
process.umask(63);
var assets = fileURLToPath(new URL("./", import.meta.url));
var systemDataDirectory = platform() === "darwin" ? join(homedir(), "Library", "Application Support") : platform() === "win32" ? process.env.LOCALAPPDATA || join(homedir(), "AppData", "Local") : process.env.XDG_DATA_HOME || join(homedir(), ".local", "share");
var dataDirectory = process.env.PARALLEL_WORLDS_DATA_DIR || join(systemDataDirectory, "Parallel Worlds");
if (!isAbsolute(dataDirectory)) throw new Error("PARALLEL_WORLDS_DATA_DIR must be an absolute path.");
var owner = "local-user";
var database = openDatabase(dataDirectory, join(assets, "migrations"));
var bucket = openFiles(join(dataDirectory, "media"));
var media = new MediaStore(database, bucket, owner);
var projects = new ProjectStore(database, owner);
var transcription = new TranscriptionService(database, owner, media, void 0, false, fetch, createTranscriber(dataDirectory));
var html = await readFile(join(assets, "workspace.html"), "utf8");
var browserHtml = html.replace("window.__PARALLEL_WORLDS_EMBEDDED__=true", "window.__PARALLEL_WORLDS_EMBEDDED__=false");
var gridName = "uk_os_OSTN15_NTv2_OSGBtoETRS.tif";
var browserGrant = `/${randomBytes(32).toString("hex")}/`;
var origin;
async function browserRequest(req) {
	if (req.headers.host !== new URL(origin).host || !req.url?.startsWith(browserGrant)) return new Response(null, { status: 404 });
	const url = new URL(req.url, origin);
	if (!url.pathname.startsWith(browserGrant)) return new Response(null, { status: 404 });
	const path = url.pathname.slice(browserGrant.length);
	if (req.method === "GET" && path === "") return new Response(browserHtml, { headers: {
		"Content-Type": "text/html; charset=utf-8",
		"Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' blob: data:; media-src 'self' blob: data:; worker-src 'self' blob:; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'"
	} });
	if (req.headers.origin && req.headers.origin !== origin || req.headers["sec-fetch-site"] === "cross-site") return new Response(null, { status: 403 });
	if (req.method === "GET" && path === `grids/${gridName}`) return new Response(await readFile(join(assets, "grids", gridName)), { headers: { "Content-Type": "image/tiff" } });
	if (req.method === "GET" && path.startsWith("api/media/")) {
		const header = new Headers();
		if (req.headers.range) header.set("range", req.headers.range);
		const { object, record } = await media.read(path.slice(10), void 0, header.has("range") ? header : void 0);
		const headers = new Headers({
			"Content-Type": record.mimeType,
			"Accept-Ranges": "bytes"
		});
		const range = object.range;
		if (range && "offset" in range && typeof range.length === "number") {
			const offset = range.offset ?? 0;
			headers.set("Content-Range", `bytes ${offset}-${offset + range.length - 1}/${record.bytes}`);
			headers.set("Content-Length", String(range.length));
			return new Response(object.body, {
				status: 206,
				headers
			});
		}
		headers.set("Content-Length", String(record.bytes));
		return new Response(object.body, { headers });
	}
	if (req.method !== "POST") return new Response(null, { status: 404 });
	const headers = new Headers();
	for (const [name, value] of Object.entries(req.headers)) if (typeof value === "string") headers.set(name, value);
	const request = new Request(url, {
		method: "POST",
		headers,
		body: Readable.toWeb(req),
		duplex: "half"
	});
	if (path === "api/tool") {
		const body = object({
			name: string(),
			arguments: unknown().optional()
		}).parse(await readJson(request));
		return Response.json(await runTool(projects, body.name, body.arguments ?? {}, media, transcription));
	}
	if (path === "api/media") {
		if (headers.get("x-material-authorised") !== "true" || !request.body) throw new AppError("Choose a file and confirm that you have permission to import it.");
		const projectId = string().uuid().parse(url.searchParams.get("projectId"));
		const saved = await media.save(projectId, url.searchParams.get("name") ?? "Imported file", request.body, Number(headers.get("content-length")) || void 0);
		return Response.json({ media: saved });
	}
	return new Response(null, { status: 404 });
}
async function send(res, response) {
	res.writeHead(response.status, {
		...Object.fromEntries(response.headers),
		"Cache-Control": "no-store",
		"Referrer-Policy": "no-referrer",
		"X-Content-Type-Options": "nosniff",
		"Cross-Origin-Resource-Policy": "same-origin"
	});
	if (response.body) await pipeline(Readable.fromWeb(response.body), res);
	else res.end();
}
var server = createServer((req, res) => {
	browserRequest(req).catch(errorResponse).then((response) => send(res, response)).catch(() => res.destroy());
});
await new Promise((resolve, reject) => {
	server.once("error", reject);
	server.listen(0, "127.0.0.1", () => {
		server.off("error", reject);
		resolve();
	});
});
var address = server.address();
if (!address || typeof address === "string") throw new Error("The local workspace could not start.");
origin = `http://127.0.0.1:${address.port}`;
var local = {
	html,
	url: origin + browserGrant,
	transcription
};
if (process.argv.includes("--browser")) process.stdout.write(`${local.url}\n`);
else {
	async function receive(line) {
		if (Buffer.byteLength(line) > 2 * 1024 * 1024) return;
		let message;
		try {
			message = JSON.parse(line);
		} catch {
			process.stdout.write(`${JSON.stringify({
				jsonrpc: "2.0",
				id: null,
				error: {
					code: -32700,
					message: "Invalid JSON."
				}
			})}\n`);
			return;
		}
		if (!message || typeof message !== "object" || !("id" in message)) return;
		const response = await handleMcp(new Request(`${origin}/mcp`, {
			method: "POST",
			body: line,
			headers: { "oai-authenticated-user-id": owner }
		}), database, bucket, void 0, false, local);
		if (response.status !== 202) process.stdout.write(`${await response.text()}\n`);
	}
	const tasks = /* @__PURE__ */ new Set();
	for await (const line of createInterface({
		input: process.stdin,
		crlfDelay: Infinity
	})) {
		const task = receive(line).catch(() => {
			process.stderr.write("A Parallel Worlds MCP request failed.\n");
		});
		tasks.add(task);
		task.finally(() => tasks.delete(task));
	}
	await Promise.allSettled(tasks);
	server.close();
}
//#endregion
export {};
