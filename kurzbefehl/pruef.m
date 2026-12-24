// Lässt Apples eigenen Code (WorkflowKit) Teile des Kurzbefehls einlesen und wieder ausgeben: Was er nicht versteht, fehlt danach.
#import <Foundation/Foundation.h>
#import <dlfcn.h>
#import <objc/runtime.h>
#import <objc/message.h>
#define P(...) do { printf("%s\n", [[NSString stringWithFormat:__VA_ARGS__] UTF8String]); } while (0)
#define S(x) sel_registerName(x)
static NSString *xml(id o) { NSData *d = o ? [NSPropertyListSerialization dataWithPropertyList:o format:NSPropertyListXMLFormat_v1_0 options:0 error:nil] : nil; NSString *s = d ? [[NSString alloc] initWithData:d encoding:NSUTF8StringEncoding] : [NSString stringWithFormat:@"kein plist: %@", o]; NSRange r = [s rangeOfString:@"<plist version=\"1.0\">"]; return r.length ? [s substringFromIndex:NSMaxRange(r)] : s; }
static id ruf(id o, const char *s) { return [o respondsToSelector:S(s)] ? ((id(*)(id, SEL))objc_msgSend)(o, S(s)) : nil; }
static BOOL hat(Class c, SEL s) { for (; c; c = class_getSuperclass(c)) { unsigned k = 0; Method *m = class_copyMethodList(c, &k); BOOL j = NO; for (unsigned i = 0; i < k; i++) if (method_getName(m[i]) == s) j = YES; free(m); if (j) return YES; } return NO; }
int main(int argc, char **argv) { @autoreleasepool {
  setvbuf(stdout, NULL, _IOLBF, 0); SEL ini = S("initWithSerializedRepresentation:variableProvider:parameter:");
  for (NSString *f in @[@"/System/Library/PrivateFrameworks/ContentKit.framework/ContentKit", @"/System/Library/PrivateFrameworks/WorkflowKit.framework/WorkflowKit"]) dlopen(f.UTF8String, RTLD_NOW);
  NSString *was = @(argc > 1 ? argv[1] : "liste");
  if ([was isEqual:@"liste"]) { unsigned k = 0; Class *L = objc_copyClassList(&k); NSMutableArray *N = [NSMutableArray array]; for (unsigned i = 0; i < k; i++) { const char *im = class_getImageName(L[i]); if (im && (strstr(im, "WorkflowKit") || strstr(im, "ContentKit")) && hat(L[i], ini)) [N addObject:@(class_getName(L[i]))]; } P(@"%@", [[N sortedArrayUsingSelector:@selector(compare:)] componentsJoinedByString:@"\n"]); return 0; }
  if ([was isEqual:@"muster"]) {
    Class D = NSClassFromString(@"WFDateFormatVariableAggrandizement"), E = NSClassFromString(@"WFPropertyVariableAggrandizement");
    id d = ((id(*)(id, SEL, BOOL))objc_msgSend)([D alloc], S("initWithISO8601DateStyleAndTime:"), YES); P(@"ISO 8601: %@", xml(ruf(d, "dictionary") ?: ruf(d, "serializedRepresentation")));
    d = ((id(*)(id, SEL, id))objc_msgSend)([D alloc], S("initWithCustomDateFormat:"), @"yyyy-MM-dd HH:mm"); P(@"Eigenes Format: %@", xml(ruf(d, "dictionary")));
    id e = ((id(*)(id, SEL, id, id))objc_msgSend)([E alloc], S("initWithPropertyName:propertyUserInfo:"), @"Start Date", nil); P(@"Teil: %@", xml(ruf(e, "dictionary"))); return 0; }
  // lesen <datei> <aktion> <schlüssel> <klasse>
  NSDictionary *w = [NSDictionary dictionaryWithContentsOfFile:@(argv[2])]; id rep = w[@"WFWorkflowActions"][atoi(argv[3])][@"WFWorkflowActionParameters"][@(argv[4])]; Class c = NSClassFromString(@(argv[5])); if (!rep || !c) { P(@"fehlt: %s", argv[5]); return 1; }
  id st = ((id(*)(id, SEL, id, id, id))objc_msgSend)([c alloc], ini, rep, nil, nil); P(@"%s %s: %@ (%@)", argv[5], argv[4], st ? @"gelesen" : @"NICHT gelesen", [st class]); if (!st) return 2;
  id z = ruf(st, "serializedRepresentation"); P(@"gleich: %@", [z isEqual:rep] ? @"ja" : @"nein"); if (![z isEqual:rep]) P(@"zurück: %@", xml(z));
  for (id v in ruf(st, "containedVariables") ?: @[]) P(@"  Variable %@: %@", [v class], xml(ruf(v, "dictionary") ?: ruf(v, "serializedRepresentation")));
  id kv = ruf(st, "keyValuePairs"); for (id p in kv ?: @[]) { P(@"  Paar %@ -> %@", [ruf(p, "key") description], [ruf(p, "value") class]); for (id q in ruf(ruf(p, "value"), "keyValuePairs") ?: @[]) { P(@"    Paar %@ -> %@", [ruf(q, "key") description], [ruf(q, "value") class]); for (id r in ruf(ruf(q, "value"), "keyValuePairs") ?: @[]) P(@"      Paar %@ -> %@ %@", [ruf(r, "key") description], [ruf(r, "value") class], [ruf(r, "value") description]); } }
} return 0; }
