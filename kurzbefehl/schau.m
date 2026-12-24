// Liest nur nach, wie Apples eigene Kurzbefehle-App die Health-Aktion benennt. Ändert nichts.
#import <Foundation/Foundation.h>
#import <dlfcn.h>
#import <objc/runtime.h>
#import <objc/message.h>
#import <mach-o/dyld.h>
#import <mach-o/getsect.h>
#define P(...) do { printf("%s\n", [[NSString stringWithFormat:__VA_ARGS__] UTF8String]); } while (0)
static BOOL unser(const char *n) { return n && (strstr(n, "WorkflowKit") || strstr(n, "ContentKit") || strstr(n, "ActionKit") || strstr(n, "WorkflowUI") || strstr(n, "HealthKit.framework")); }
static void methoden(NSString *n) {
  Class c = NSClassFromString(n); if (!c) { P(@"-- %@ fehlt", n); return; }
  P(@"== %@ : %s [%s]", n, class_getSuperclass(c) ? class_getName(class_getSuperclass(c)) : "-", class_getImageName(c) ?: "?"); unsigned k = 0;
  Method *m = class_copyMethodList(object_getClass(c), &k); for (unsigned i = 0; i < k; i++) P(@"  + %s", sel_getName(method_getName(m[i]))); free(m);
  m = class_copyMethodList(c, &k); for (unsigned i = 0; i < k; i++) P(@"  - %s", sel_getName(method_getName(m[i]))); free(m);
}
static id hol(id o, NSString *k) { @try { return [o valueForKey:k]; } @catch (NSException *e) { return @"?"; } }
int main(int argc, char **argv) { @autoreleasepool {
  setvbuf(stdout, NULL, _IOLBF, 0);
  for (NSString *f in @[@"/System/Library/Frameworks/HealthKit.framework/HealthKit", @"/System/Library/PrivateFrameworks/ContentKit.framework/ContentKit", @"/System/Library/PrivateFrameworks/WorkflowKit.framework/WorkflowKit", @"/System/Library/PrivateFrameworks/ActionKit.framework/ActionKit"]) P(@"lade %@: %s", f.lastPathComponent, dlopen(f.UTF8String, RTLD_NOW) ? "ja" : dlerror());
  NSString *was = argc > 1 ? @(argv[1]) : @"klassen";
  if ([was isEqual:@"texte"]) {
    for (uint32_t i = 0; i < _dyld_image_count(); i++) { const char *n = _dyld_get_image_name(i); if (!unser(n)) continue;
      for (NSString *sec in @[@"__cstring", @"__objc_methname"]) { if ([sec isEqual:@"__objc_methname"]) continue; unsigned long sz = 0; const char *p = (const char *)getsectiondata((const struct mach_header_64 *)_dyld_get_image_header(i), "__TEXT", sec.UTF8String, &sz), *e = p + sz; P(@"#### %s %@ %lu", n, sec, sz); while (p && p < e) { size_t l = strlen(p); if (l > 1 && l < 200) printf("%s\n", p); p += l + 1; } } }
    return 0; }
  if ([was isEqual:@"klassen"]) {
    unsigned k = 0; Class *L = objc_copyClassList(&k); NSMutableArray *N = [NSMutableArray array]; for (unsigned i = 0; i < k; i++) { const char *im = class_getImageName(L[i]); NSString *n = @(class_getName(L[i])); if (unser(im) && !strstr(im, "HealthKit.framework") && ([n containsString:@"Health"] || [n containsString:@"HKS"] || [n containsString:@"WFHK"] || [n containsString:@"Dictionary"] || [n containsString:@"PredicateT"] || [n containsString:@"FilterP"] || [n containsString:@"WorkflowFile"] || [n containsString:@"Aggrandizement"])) [N addObject:n]; }
    P(@"Klassen: %@", [[N sortedArrayUsingSelector:@selector(compare:)] componentsJoinedByString:@" "]);
    for (NSString *n in @[@"WFHealthQuantityContentItem", @"WFHealthSampleContentItem", @"WFHKSampleContentItem", @"WFHealthKitHelper", @"WFFindHealthSamplesAction", @"WFFilterHealthSamplesAction", @"WFHKQuantitySampleFilterAction", @"WFDictionaryParameterState", @"WFDictionarySubstitutableParameterState", @"WFContentPredicateTableParameterState", @"WFContentItemFilterParameterState", @"WFWorkflowFile", @"WFWorkflowRecord", @"WFWorkflow", @"WFVariableString", @"WFVariableStringParameterState", @"WFDateFormatVariableAggrandizement", @"WFPropertyVariableAggrandizement", @"WFContentProperty", @"WFContentPropertyBuilder", @"WFStringSubstitutableState"]) methoden(n);
    return 0; }
  if ([was isEqual:@"felder"]) {
    unsigned k = 0; Class *L = objc_copyClassList(&k); for (unsigned i = 0; i < k; i++) { NSString *n = @(class_getName(L[i])); const char *im = class_getImageName(L[i]); if (!unser(im) || !([n hasSuffix:@"ContentItem"]) || !([n containsString:@"Health"] || [n containsString:@"HK"] || [n containsString:@"Workout"])) continue;
      P(@"== %@", n); @try { NSArray *b = ((id(*)(id, SEL))objc_msgSend)(L[i], sel_registerName("propertyBuilders")); for (id p in b) P(@"  Name=%@ | userInfo=%@ | Klasse=%@ | multi=%@", hol(p, @"name"), hol(p, @"userInfo"), hol(p, @"propertyClass"), hol(p, @"multipleValues")); } @catch (NSException *e) { P(@"  Fehler %@", e); }
      @try { P(@"  typ: %@ / %@", ((id(*)(id, SEL))objc_msgSend)(L[i], sel_registerName("typeDescription")), ((id(*)(id, SEL))objc_msgSend)(L[i], sel_registerName("pluralTypeDescription"))); } @catch (NSException *e) { P(@"  Fehler %@", e); } }
    return 0; }
} return 0; }
