package ast;

import types.*;
import symboltable.*;

public class AstDecArrayTypedef extends AstDec
{
	public String name;
	public String type;

	public AstDecArrayTypedef(String name, String type)
	{
		serialNumber = AstNodeSerialNumber.getFresh();
		this.name = name;
		this.type = type;
	}

	public Type semantMe()
	{
		SymbolTable st = SymbolTable.getInstance();
		
		if (!st.inGlobalScope()) 
		{
			throwError();
		}

		if (st.findInCurrentScope(name) != null) 
		{
			throwError();
		}

		Type elemType = st.findType(type);
		if (!Type.isValidVarType(elemType)) 
		{
			throwError();
		}

		st.enterType(name, new TypeArray(name, elemType));
		return null;
	}
}